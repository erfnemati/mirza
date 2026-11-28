# Mirza product page

## What a visitor should learn

Someone who writes by speaking needs to see where their words go, whether their language and device fit, and what they will pay. The page opens with the everyday action of speaking into the app they already use. A working sample then shows the difference between plain dictation, optional revision and a voice task. The download section gives visitors the right installer and a way to choose another system.

## Visual direction

Keep Mirza’s existing turquoise microphone and simple wordmark. Give the page a dark ink-green opening, with a compact voice indicator above an illustrated message draft beside the headline. Pair large, tightly set sans-serif type with a contrasting italic serif for the second line of the headline. The showcase puts each sample’s waveform on dark green, with the speech and its written result on light paper below. Carry the teal and ink colors through controls, focus rings and section dividers.

The reference makes its core action and platform choices immediately legible. Mirza can do that with its own wording, illustration, examples, typography and layout. [Reference product page](https://anoma.ly/hex/)

## Hero illustration

An original message composer shows a short draft in a text box. The microphone and wave move while the text appears. The illustration and its playback control use HTML, CSS and Mirza’s icons.

Lee Martin's voice studies show how a small set of shapes can communicate speech. Animorio's voice-message study pairs sound cues with a legible, contextual transcript. Mirza uses the underlying ideas in its own illustration and code. [Lee Martin on CodePen](https://codepen.io/leemartin/pen/vYdoBdB) · [Animorio voice message study](https://animorio.com/en/animations/voice-message-whose-waveform-fills-as-it-plays/)

## Reading and interaction order

1. The header links to examples, the comparison, downloads and source. The language menu displays flags alongside language names and links to each language’s page. The hero describes typing into any text box. The app examples show the names and icons of common chat, email, document, coding and AI tools. The main button names the detected platform when possible. A second link takes visitors to the sample.
2. The showcase offers a work message, a longer draft with corrections, and a timed reminder in each of the 16 page languages. Each page has recordings and transcripts in its own language. The output stays blank until playback starts.
3. A short setup section covers the desktop shortcut and Android bubble, the three speech providers, and what happens when optional AI revision or Google Tasks is enabled. Distinguish provider billing, audio transmission and text revision.
4. All four platforms stay reachable. Windows offers the x64 installer and portable archive. The universal macOS disk image supports Intel and Apple silicon. Linux users choose DEB, RPM or a tar archive for x86_64 or ARM64. Android users get the APK and its setup guide. Unsupported and unknown devices see the full chooser. Without JavaScript the chooser and release links still work.
5. The footer links to the repository, license and release history.

## Recorded examples and motion

The hero cycles through three captions in the current language. Its microphone pulses and its wave moves throughout the loop. The pause control stops the captions, microphone and wave. When reduced motion is enabled, the first caption stays visible and the visitor can start the loop with the play control.

Each play button starts a local MP3. The first sound is Mirza’s rising listening cue. As speech plays, words arrive with the original script direction. Plain dictation updates the output as you listen. On revision and task examples, the prepared result appears around the stop cue. Playback can pause, resume or replay. Choosing another example or language stops the previous one.

The recorded voice is Soniox `tts-rt-v2`. Each locale has a separate voice choice and three prepared scripts. The renderer takes the character alignment returned by Soniox, maps it to the original script and measures the audio envelope after adding Mirza’s own start and stop sounds. The site segments CJK and other scripts with the browser's word segmenter and uses a slight delay from the measured onset. It downloads audio only when played. Screen readers retain a full transcript, and reduced motion leaves the captions and graphic static. [Soniox timestamp documentation](https://docs.soniox.com/tts/rt/timestamps) · [MDN on reduced motion](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/prefers-reduced-motion)

The audio refresh runs on the development server. [How to regenerate demos](marketing-site-voices.md)

## Delivery and verification

The site has 16 localized pages. English is at the root. Other languages have their own path, such as `/fa/`, `/ar/` or `/fr/`. Persian and Arabic use right-to-left layout and a locally hosted Vazirmatn font. Each locale loads its own recordings and timing files. [Soniox language list](https://docs.soniox.com/stt/concepts/supported-languages)

The Python standard-library build uses the template, translations and local assets in `site/` to generate static pages, canonical URLs, language alternates and a sitemap. Relative assets work under the `/mirza/` GitHub Pages project path. Public GitHub release metadata resolves versioned download filenames, with a release-page fallback when a file or connection is unavailable.

Check the published asset names against the release workflow. Test platform detection, missing releases, blocked API requests, no JavaScript, keyboard controls, reduced motion, native text direction and narrow layouts. Check desktop and phone-sized renderings. Keep deployment and any push behind owner review.
