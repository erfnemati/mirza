# Generate the marketing page’s voice examples

Each of the 16 locales in `site/examples/` has a separate script for dictation, AI revision and a voice task. A locale also selects its Soniox built-in voice. Edit the spoken source and written result in that locale’s JSON. The public website plays the published MP3 and uses its timing file. It never receives a Soniox key or connects to Soniox.

Run these commands from the Mirza checkout on the development server. The renderer needs `uv`, Python 3.11 or later, FFmpeg and Rust.

For a new Soniox project key, use the hidden terminal prompt. It does not save the key in the repository or in shell history.

```sh
uv run --python /usr/bin/python3 scripts/dev/render-site-voices.py --prompt-key
```

To reuse the Soniox key that Mirza already saved for your account:

```sh
uv run --python /usr/bin/python3 scripts/dev/render-site-voices.py --use-mirza-key
```

The renderer can also use an existing `MIRZA_SONIOX_API_KEY` or `SONIOX_API_KEY` environment variable. Never add a key to `site/`, example scripts, Git or a GitHub Pages secret. The renderer only needs the project key during generation and shows only progress or a safe error. It uses the server’s configured proxy. Sending voice requests incurs Soniox TTS charges, separate from users’ dictation costs.

Unchanged recordings are reused. Use `--locale fa --mode revise` for one clip, or repeat `--locale` for a few languages. Use `--force` only when you intentionally want another billable synthesis of the same script. The generated audio and timing files belong under `site/assets/audio/`. The timing data describes Soniox’s normalized input and is mapped to the source phrase before export. The renderer mixes Mirza’s own start and stop cues into the files.

When reviewing a generated clip, listen for the correction and confirm its result reflects the last choice. In the site, change language while playback is active and verify the next sample belongs to the new locale. Arabic and Persian should lay out right to left, and the raw words should appear as they are spoken. Refreshing a locale should work without making any browser request to Soniox. [Soniox model](https://docs.soniox.com/tts/models) · [Soniox timestamps](https://docs.soniox.com/tts/rt/timestamps) · [Soniox API pricing](https://soniox.com/pricing).
