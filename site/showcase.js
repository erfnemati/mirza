"use strict";

(() => {
  const showcase = document.querySelector("[data-showcase]");
  const localeStrings = document.querySelector("#locale-strings");
  if (!showcase || !localeStrings) return;
  const strings = JSON.parse(localeStrings.textContent);

  const play = showcase.querySelector("[data-play]");
  const transport = showcase.querySelector(".sample-transport");
  const wave = showcase.querySelector(".sample-wave");
  const clock = showcase.querySelector(".sample-clock");
  const status = showcase.querySelector("[data-player-status]");
  const resultLabel = showcase.querySelector("[data-result-label]");
  const choices = [...showcase.querySelectorAll("[data-clip]")];
  const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
  const assetRoot = new URL("./assets/audio/", document.currentScript.src);
  const exampleRoot = new URL("./examples/", document.currentScript.src);
  const captionDelayMs = 55;

  const modes = {
    dictate: "playerTyped",
    revise: "playerRevised",
    task: "playerTask",
  };
  const labels = {
    loading: "playerLoading",
    unavailable: "playerUnavailable",
    idle: "playerPlay",
    playing: "playerPause",
    paused: "playerResume",
    ended: "playerReplay",
    error: "playerError",
  };

  function transcript(selector, empty) {
    const element = showcase.querySelector(selector);
    const visual = document.createElement("span");
    visual.setAttribute("aria-hidden", "true");
    const accessible = document.createElement("span");
    accessible.className = "sr-only";
    const initial = empty ? "" : element.textContent;
    visual.textContent = initial;
    accessible.textContent = initial;
    element.replaceChildren(visual, accessible);
    return { element, visual, accessible };
  }
  const spoken = transcript("[data-spoken]");
  const written = transcript("[data-written]", true);

  const locale = document.documentElement.lang;
  let examples;
  let mode = "dictate";
  let clip;
  let timings;
  let media;
  let state = "loading";
  let clipRequest = 0;
  let frame;
  let captions = [];
  let resultStops = [];
  let finalStarted;
  let bars = [];
  let lastBar = -2;

  const setText = (node, text) => {
    if (node.textContent !== text) node.textContent = text;
  };

  function updateLabels() {
    const button = strings[state === "error" ? labels.idle : labels[state]];
    play.setAttribute("aria-label", button);
    play.title = button;
    play.disabled = !timings || state === "loading";
    setText(resultLabel, strings[modes[mode]]);
    const showNotice = ["loading", "unavailable", "error"].includes(state);
    const notice = showNotice ? strings[labels[state]] : state === "ended" ? strings.playerEnded : "";
    setText(status, notice);
    status.classList.toggle("sr-only", !showNotice);
  }

  function setState(value) {
    if (frame) cancelAnimationFrame(frame);
    frame = undefined;
    state = value;
    showcase.dataset.state = value;
    updateLabels();
    render();
  }

  function wordStops(text) {
    // Intl handles languages without spaces. Keep the visible caption in one
    // text node so Arabic shaping and mixed-direction phrases stay intact.
    let parts;
    if (typeof Intl.Segmenter === "function") {
      parts = [...new Intl.Segmenter(locale, { granularity: "word" }).segment(text)]
        .map(({ segment, isWordLike }) => [segment, isWordLike]);
    } else {
      const tokens = locale === "ja" || locale === "zh" ? Array.from(text) : text.match(/\s+|[^\s]+/gu);
      parts = tokens.map(part => [part, /[\p{L}\p{N}]/u.test(part)]);
    }
    const positions = [];
    let index = 0;
    let codePoint = 0;
    for (const [part, word] of parts) {
      if (word) positions.push({ start: codePoint, end: index + part.length });
      else if (positions.length) positions[positions.length - 1].end = index + part.length;
      index += part.length;
      codePoint += Array.from(part).length;
    }
    return positions;
  }

  function render() {
    if (!clip) return 1;
    const elapsed = state === "ended" ? timings?.duration || 0 : Math.round((media?.currentTime || 0) * 1000);
    const active = state === "playing" || state === "paused";
    const animate = active && !reducedMotion.matches;
    let end = 0;
    if (animate) {
      for (const caption of captions) {
        if (caption.at > elapsed) break;
        end = caption.end;
      }
    }
    const finished = state === "ended";
    const dictating = active && mode === "dictate";
    const prefix = animate ? clip.spoken.slice(0, end) : clip.spoken;
    const resultProgress = finalStarted === undefined || reducedMotion.matches ? 1
      : Math.min(1, (performance.now() - finalStarted) / 520);
    const partialResult = resultProgress === 1 ? clip.written
      : clip.written.slice(0, resultStops[Math.floor(resultStops.length * resultProgress) - 1]?.end || 0);
    setText(spoken.visual, prefix);
    setText(written.visual, finished ? partialResult : dictating ? prefix : "");
    setText(written.accessible, finished ? clip.written : dictating && !animate ? prefix : "");
    spoken.element.classList.toggle("is-writing", animate && elapsed < timings.resultAt);
    written.element.classList.toggle("is-writing", (animate && dictating) || resultProgress < 1);

    function timeLabel(ms) {
      const seconds = Math.floor(ms / 1000);
      return Math.floor(seconds / 60) + ":" + String(seconds % 60).padStart(2, "0");
    }
    setText(clock, timeLabel(elapsed) + " / " + timeLabel(timings?.duration || 0));
    const bar = timings && !reducedMotion.matches
      ? Math.min(bars.length, Math.floor(elapsed / timings.duration * bars.length)) : -1;
    if (lastBar !== bar) {
      lastBar = bar;
      bars.forEach((mark, i) => {
        mark.classList.toggle("passed", i < bar);
        mark.classList.toggle("crest", i === bar && active);
      });
    }
    return resultProgress;
  }

  function tick() {
    const finishing = render() < 1;
    if ((state === "playing" || finishing) && !reducedMotion.matches) frame = requestAnimationFrame(tick);
  }

  function releaseMedia() {
    if (!media) return;
    const previous = media;
    media = undefined;
    previous.pause();
    previous.removeAttribute("src");
    previous.load();
    previous.remove();
  }

  async function json(url) {
    const response = await fetch(url);
    if (!response.ok) throw new Error("Sample file unavailable");
    return response.json();
  }

  async function selectClip(next) {
    if (!examples) return;
    const sequence = ++clipRequest;
    releaseMedia();
    mode = next;
    clip = examples[mode];
    timings = undefined;
    captions = [];
    finalStarted = undefined;
    resultStops = mode === "dictate" ? [] : wordStops(clip.written);
    lastBar = -2;
    bars = [];
    wave.replaceChildren();
    for (const button of choices) button.setAttribute("aria-pressed", String(button.dataset.clip === mode));
    for (const [item, text] of [[spoken, clip.spoken], [written, ""]]) {
      item.element.lang = locale;
      item.element.dir = locale === "ar" || locale === "fa" ? "rtl" : "ltr";
      setText(item.accessible, text);
    }
    setState("loading");
    try {
      const data = await json(new URL(locale + "/" + mode + ".json", assetRoot));
      if (sequence !== clipRequest) return;
      if (data.onsets.length !== Array.from(clip.spoken).length || !data.duration) throw new Error("Timing data does not match the clip");
      timings = data;
      captions = wordStops(clip.spoken).map(({ start, end }) => ({ at: timings.onsets[start] + captionDelayMs, end }));
      bars = timings.peaks.map(peak => {
        const mark = document.createElement("i");
        mark.style.height = Math.max(5, peak) + "%";
        return mark;
      });
      wave.replaceChildren(...bars);
      setState("idle");
    } catch {
      if (sequence === clipRequest) setState("unavailable");
    }
  }

  async function loadExamples() {
    for (const button of choices) button.disabled = true;
    setState("loading");
    try {
      const response = await json(new URL(locale + ".json", exampleRoot));
      examples = response.clips;
      for (const button of choices) button.disabled = false;
      selectClip(mode);
    } catch {
      setState("unavailable");
    }
  }

  function createMedia() {
    const audio = document.createElement("audio");
    audio.preload = "none";
    audio.src = new URL(locale + "/" + mode + ".mp3", assetRoot);
    audio.addEventListener("playing", () => {
      if (media !== audio || audio.paused) return;
      setState("playing");
      tick();
    });
    audio.addEventListener("timeupdate", () => { if (media === audio) render(); });
    audio.addEventListener("pause", () => {
      if (media === audio && !audio.ended && state === "playing") setState("paused");
    });
    audio.addEventListener("ended", () => {
      if (media !== audio) return;
      if (mode !== "dictate" && !reducedMotion.matches) finalStarted = performance.now();
      setState("ended");
      tick();
    });
    audio.addEventListener("error", () => { if (media === audio) setState("error"); });
    transport.append(audio);
    return audio;
  }

  play.addEventListener("click", async () => {
    if (state === "playing") {
      media.pause();
      setState("paused");
      return;
    }
    if (!timings) return;
    if (!media) media = createMedia();
    const audio = media;
    if (state === "error") audio.load();
    if (state === "ended") audio.currentTime = 0;
    finalStarted = undefined;
    setState("playing");
    try {
      await audio.play();
    } catch (error) {
      if (media === audio && error.name !== "AbortError") setState("error");
    }
  });

  for (const button of choices) {
    button.hidden = false;
    button.addEventListener("click", () => selectClip(button.dataset.clip));
  }
  transport.hidden = false;
  const motionChanged = () => {
    if (frame) cancelAnimationFrame(frame);
    tick();
  };
  if (reducedMotion.addEventListener) reducedMotion.addEventListener("change", motionChanged);
  else reducedMotion.addListener(motionChanged);
  document.addEventListener("visibilitychange", () => { if (document.hidden) media?.pause(); });
  window.addEventListener("pagehide", () => media?.pause());
  loadExamples();
})();
