#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["websockets==15.0.1"]
# ///
"""Generate static Soniox demo audio and transcript timing for the product site."""

import argparse
import base64
import difflib
import getpass
import hashlib
import io
import json
import math
import os
import subprocess
import sys
import tempfile
import tomllib
import unicodedata
import wave
from array import array
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import NamedTuple

from websockets.sync.client import connect

ROOT = Path(__file__).resolve().parents[2]
EXAMPLES = ROOT / "site/examples"
ASSETS = ROOT / "site/assets/audio"
ENDPOINT = "wss://tts-rt.soniox.com/tts-websocket"
MODEL = "tts-rt-v2"
SAMPLE_RATE = 24_000
MODES = ("dictate", "revise", "task")
SCHEMA = 1


class RenderError(Exception):
    """A safe, user-facing error with no response bodies or credentials."""


class VoiceAudio(NamedTuple):
    pcm: bytes
    characters: list[tuple[str, float]]


def credential(use_mirza_key: bool, prompt_key: bool) -> str:
    for name in ("MIRZA_SONIOX_API_KEY", "SONIOX_API_KEY"):
        if key := os.environ.get(name, "").strip():
            return key
    if use_mirza_key:
        config = Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config")))
        try:
            with (config / "mirza/keys.toml").open("rb") as stream:
                key = tomllib.load(stream).get("soniox", "")
            if isinstance(key, str) and key.strip():
                return key.strip()
        except (OSError, ValueError):
            pass
    if prompt_key and (key := getpass.getpass("Soniox project API key: ").strip()):
        return key
    raise RenderError("No Soniox project key. Use --prompt-key or --use-mirza-key.")


def synthesize(key: str, lang: str, voice: str, text: str) -> VoiceAudio:
    chunks = []
    characters = []
    try:
        with connect(
            ENDPOINT, additional_headers={"Authorization": "Bearer " + key},
            open_timeout=15, close_timeout=4, ping_interval=None,
        ) as client:
            client.send(json.dumps({
                "model": MODEL, "language": lang, "voice": voice, "audio_format": "pcm_s16le",
                "sample_rate": SAMPLE_RATE, "stream_id": "example", "return_timestamps": True,
            }))
            client.send(json.dumps({"text": text, "text_end": True, "stream_id": "example"}))
            while True:
                message = json.loads(client.recv(timeout=60))
                if "error_code" in message:
                    code = message["error_code"]
                    safe = code if isinstance(code, (int, str)) and str(code).replace("_", "").isalnum() else "unknown"
                    raise RenderError(f"Soniox synthesis returned {safe}.")
                if payload := message.get("audio"):
                    chunks.append(base64.b64decode(payload, validate=True))
                if stamps := message.get("timestamps"):
                    characters.extend(zip(stamps["characters"], stamps["character_start_times_seconds"], strict=True))
                if message.get("terminated"):
                    break
    except RenderError:
        raise
    except Exception as error:
        response = getattr(error, "response", None)
        status = getattr(response, "status_code", None)
        suffix = f", HTTP {status}" if isinstance(status, int) else ""
        raise RenderError(f"Soniox connection failed ({type(error).__name__}{suffix}).") from None
    data = b"".join(chunks)
    if len(data) < SAMPLE_RATE // 5 or len(data) % 2 or not characters:
        raise RenderError("Soniox returned incomplete audio or timing data.")
    return VoiceAudio(data, characters)


def normalized(char: str) -> str:
    # Persian and Arabic code points can be normalized differently by the service.
    equivalences = {"ي": "ی", "ى": "ی", "ك": "ک"}
    return "".join(equivalences.get(c, c) for c in unicodedata.normalize("NFKD", char.casefold())
                   if unicodedata.category(c)[0] in "LN")


def alignment(text: str, voice: VoiceAudio, padding: float) -> tuple[list[int], float]:
    # Soniox timestamps normalized text. Map those characters back to the exact
    # transcript we display, then fill punctuation and normalization gaps.
    original = [(c, i) for i, char in enumerate(text) for c in normalized(char)]
    received = [(c, time) for char, time in voice.characters for c in normalized(char)]
    matches = difflib.SequenceMatcher(
        None, [item[0] for item in original], [item[0] for item in received], autojunk=False
    )
    points = {original[a + i][1]: received[b + i][1]
              for a, b, n in matches.get_matching_blocks() for i in range(n)}
    score = matches.ratio()
    if score < 0.76 or not points:
        raise RenderError(f"Soniox text alignment is too low ({score:.0%}). Review this script.")
    duration = len(voice.pcm) / (2 * SAMPLE_RATE)
    # Keep punctuation and whitespace adjacent to the previous mapped character.
    # Missing spoken characters between mapped anchors get interpolated.
    anchors = sorted(points)
    result = []
    right = 0
    for i, char in enumerate(text):
        while right < len(anchors) - 1 and i > anchors[right]:
            right += 1
        end = anchors[right]
        start = anchors[max(0, right - 1)]
        when = points.get(i, points[start])
        if i not in points and normalized(char) and start < i < end:
            when += (points[end] - when) * (i - start) / (end - start)
        time = round((min(duration, max(0, when)) + padding) * 1000)
        result.append(max(time, result[-1] if result else 0))
    return result, score


def mirza_cues(work: Path) -> tuple[bytes, bytes]:
    # Call the same Rust WAV generator that ships with Mirza. The unused
    # playback function's Linux dependencies need only lightweight stubs.
    source = work / "cues.rs"
    sound = json.dumps(str(ROOT / "crates/core/src/audio/sound.rs"))
    source.write_text(f'''
extern crate self as tracing;
#[macro_export] macro_rules! debug {{ ($($tokens:tt)*) => {{ () }}; }}
mod linux {{ pub fn has_command(_: &str) -> bool {{ false }} }}
#[path = {sound}] mod sound;
fn main() {{
    let mut args = std::env::args_os().skip(1);
    std::fs::write(args.next().unwrap(), sound::wav(sound::Sound::Start, 50)).unwrap();
    std::fs::write(args.next().unwrap(), sound::wav(sound::Sound::Stop, 50)).unwrap();
}}
''')
    binary = work / "cues"
    subprocess.run(["rustc", "-Awarnings", str(source), "-o", str(binary)], check=True)
    start, stop = work / "start.wav", work / "stop.wav"
    subprocess.run([str(binary), str(start), str(stop)], check=True)
    buffers = []
    for path in (start, stop):
        with wave.open(io.BytesIO(path.read_bytes())) as audio:
            if (audio.getframerate(), audio.getnchannels(), audio.getsampwidth()) != (SAMPLE_RATE, 1, 2):
                raise RenderError("Unexpected notification sound format.")
            buffers.append(audio.readframes(audio.getnframes()))
    return buffers[0], buffers[1]


def waveform(pcm: bytes) -> list[int]:
    samples = array("h")
    samples.frombytes(pcm)
    if sys.byteorder == "big":
        samples.byteswap()
    levels = []
    for i in range(72):
        bucket = samples[len(samples) * i // 72: len(samples) * (i + 1) // 72]
        levels.append(math.sqrt(sum(item * item for item in bucket) / max(len(bucket), 1)))
    peak = max(max(levels), 1)
    return [round(level / peak * 100) for level in levels]


def render_one(key: str, clip: tuple[str, str, str, str], cues: tuple[bytes, bytes], force: bool) -> None:
    lang, mode, voice, spoken = clip
    directory = ASSETS / lang
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{mode}.mp3"
    manifest = directory / f"{mode}.json"
    signature = hashlib.sha256(json.dumps([SCHEMA, MODEL, lang, voice, spoken], ensure_ascii=False).encode()).hexdigest()
    if manifest.is_file() and path.is_file() and path.stat().st_size > 0 and not force:
        if json.loads(manifest.read_text()).get("signature") == signature:
            print(f"{lang} {mode}: unchanged", flush=True)
            return
    audio = synthesize(key, lang, voice, spoken)
    start, stop = cues
    lead = start + b"\0" * (int(0.14 * SAMPLE_RATE) * 2)
    onsets, score = alignment(spoken, audio, len(lead) / (2 * SAMPLE_RATE))
    result_at = round((len(lead) + len(audio.pcm)) / (2 * SAMPLE_RATE) * 1000)
    pcm = lead + audio.pcm + b"\0" * (int(0.12 * SAMPLE_RATE) * 2) + stop
    duration = round(len(pcm) / (2 * SAMPLE_RATE) * 1000)
    tmp = path.with_suffix(".tmp.mp3")
    try:
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SAMPLE_RATE), "-ac", "1", "-i", "pipe:0",
            "-codec:a", "libmp3lame", "-b:a", "48k", str(tmp),
        ], input=pcm, check=True)
        data = {"signature": signature, "provider": "Soniox", "model": MODEL, "voice": voice,
                "duration": duration, "resultAt": result_at, "onsets": onsets, "peaks": waveform(pcm)}
        tmp.replace(path)
        temp_manifest = manifest.with_suffix(".tmp")
        temp_manifest.write_text(json.dumps(data, separators=(",", ":")) + "\n")
        temp_manifest.replace(manifest)
    finally:
        tmp.unlink(missing_ok=True)
    print(f"{lang} {mode}: {duration/1000:.1f}s, {score:.0%} alignment", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--locale", action="append", help="Generate only these languages. Repeat as needed.")
    parser.add_argument("--mode", choices=MODES, help="Generate only this example type.")
    parser.add_argument("--jobs", type=int, choices=range(1, 5), default=2)
    parser.add_argument("--force", action="store_true", help="Regenerate audio even if the source is unchanged.")
    key_args = parser.add_mutually_exclusive_group()
    key_args.add_argument("--use-mirza-key", action="store_true", help="Use Soniox key already saved by Mirza.")
    key_args.add_argument("--prompt-key", action="store_true", help="Read an unsaved project key with no shell echo.")
    args = parser.parse_args()
    clips = []
    locales = args.locale or [path.stem for path in sorted(EXAMPLES.glob("*.json"))]
    for lang in dict.fromkeys(locales):
        if not lang.isalpha() or len(lang) != 2 or not (EXAMPLES / f"{lang}.json").is_file():
            parser.error("The requested locale is missing from site/examples.")
        source = json.loads((EXAMPLES / f"{lang}.json").read_text())
        clips.extend((lang, mode, source["voice"], source["clips"][mode]["spoken"])
                     for mode in ([args.mode] if args.mode else MODES))
    if not clips:
        parser.error("No example scripts found.")
    key = credential(args.use_mirza_key, args.prompt_key)
    with tempfile.TemporaryDirectory(prefix=".site-voices-", dir=ROOT) as work:
        cues = mirza_cues(Path(work))
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            jobs = [(clip[:2], pool.submit(render_one, key, clip, cues, args.force)) for clip in clips]
            failures = []
            for (lang, mode), job in jobs:
                try:
                    job.result()
                except (OSError, subprocess.CalledProcessError, RenderError) as error:
                    message = str(error) if isinstance(error, RenderError) else type(error).__name__
                    failures.append(f"{lang} {mode}: {message}")
            if failures:
                raise RenderError("\n".join(failures))


if __name__ == "__main__":
    try:
        main()
    except RenderError as error:
        print(error, file=sys.stderr)
        sys.exit(1)
