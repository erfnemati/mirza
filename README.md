<p align="center"><img src="assets/icons/png/mirza-128.png" width="88" alt="Mirza logo"></p>

<h1 align="center">Mirza</h1>

<p align="center"><strong>Stop typing. Speak into any text box.</strong></p>

<p align="center">
Free, open-source voice typing for Windows, macOS, Linux and Android.<br>
No subscription. You bring your own speech API key, from about $0.12 per hour of audio.
</p>

<p align="center">
<a href="https://github.com/erfnemati/mirza/releases/latest"><strong>Download Mirza</strong></a>
· <a href="#quick-start">Quick start</a>
· <a href="#what-speech-recognition-costs">What it costs</a>
· <a href="https://erfnemati.github.io/mirza/">Product site</a>
</p>

<p align="center">
<img src="docs/media/mirza-speech-settings.webp" width="800" alt="Mirza’s desktop settings on Linux, showing Soniox, ElevenLabs, OpenAI and language hints for English, Arabic and Spanish">
</p>

<p align="center"><sub>Speech settings in the Linux development build.</sub></p>

- **Works where you already write:** chats, email, documents, code editors and AI prompts.
- **Mixed languages:** Persian and English in one sentence, with proper Persian letters and half-spaces.
- **You pay only for what you say:** 20 hours of audio is about $2.40 with Soniox.
  ElevenLabs has a [free plan](https://elevenlabs.io/pricing/api) with 2.5 hours of live transcription.
- **No middleman:** no Mirza account or server. Your key stays on your device.

Mirza turns a shortcut into a microphone for the app you’re already using.
Draft an email, reply in chat, or dictate a prompt into your editor. Keep the
words you spoke, polish them with an optional AI step, or say a task and send
it to Google Tasks.

Use the same voice typing in Telegram, WhatsApp, Discord, Slack, Microsoft
Teams, Gmail, Outlook, Google Docs, Microsoft Word, Notion, VS Code, ChatGPT,
Gemini, and Claude. Open a text box as you normally would, then speak.

In Persian, *mirza* was a title for scribes and clerks. The name comes from
«میرزا بنویس», or “Mirza, write this down.” The app started as a personal project
to make it easier to get a thought into writing.

With thanks to [Ali Omidvar](https://github.com/aliomidvarrr).

If you’re looking for a **Wispr Flow or Hex alternative**, Mirza is an option
for people who want to choose how their voice is transcribed and pay their
speech provider directly. [Wispr Flow](https://wisprflow.ai/) offers a managed
dictation service. [Hex](https://anoma.ly/hex/) runs speech recognition on the
device and exposes a local transcription API. Mirza uses a cloud speech provider
for dictation and can use your own OpenAI-compatible server for optional text
revision. See the [feature and pricing research](docs/marketing-research.md).

## What you can do

- **Type by speaking.** Press a shortcut to start and stop, or hold it while
  you talk. Mirza streams speech to your chosen service and types the resulting
  phrases into the text box you opened.
- **Switch languages naturally.** Choose language hints and add words your
  provider should listen for, such as project names. Language coverage and
  within-sentence switching depend on the model.
- **Get a cleaner draft.** Use a separate shortcut for optional AI revision.
  Mirza can remove fillers and apply your last correction, or polish the whole
  draft. If revision fails, Mirza types the original. [AI revision guide](docs/ai-revision.md)
- **Say a task.** Save it to Google Tasks. If it has a clock time, Mirza can
  also create a Google Calendar event. Voice tasks support Undo and Edit, and
  tasks that are ready to send can wait for a connection. [Voice tasks guide](docs/voice-tasks.md)
- **Copy a recent dictation on desktop.** Open Recent text in Settings to copy
  the final version or the text before AI revision.
- **Dictate from your phone.** Start from a floating Android bubble and set
  gestures for dictation, revision, or voice tasks. [Android guide](docs/install-android.md)

### Desktop preview

The [development branch](https://github.com/erfnemati/mirza/tree/develop) adds a
dictation practice field in **Shortcuts**. In **Recent text**, you can search
both the original and revised text with <kbd>Ctrl</kbd>/<kbd>⌘</kbd> + <kbd>F</kbd>.
**General** also gets a
**Test connection** button, on Android too.
These changes are planned for a future installer.

<p align="center">
<img src="docs/media/mirza-recent-text.webp" width="800" alt="Mirza’s Recent text search with English, Arabic mixed with English, and Spanish sample dictations">
</p>

<p align="center"><sub>Recent text in the desktop development build, with sample dictations.</sub></p>

## Multilingual examples

These are illustrative dictations. Mirza passes the languages you select to the
provider as hints where the model supports them. Hear recorded samples on the
[product site](https://erfnemati.github.io/mirza/#demo).

| Language | Example |
| --- | --- |
| English | Please send me the updated proposal before Friday. |
| Arabic + English | <span lang="ar" dir="rtl">أرسل لي رابط المشروع على <bdi dir="ltr">Slack</bdi> بعد الاجتماع.</span> |
| Spanish | <span lang="es">Añade la revisión del presupuesto a mi lista para mañana.</span> |
| Persian + English | <span lang="fa" dir="rtl">نسخهٔ جدید را در <bdi dir="ltr">GitHub</bdi> بررسی می‌کنم.</span> |

[Soniox STT v6](https://docs.soniox.com/stt/concepts/supported-languages) supports
60+ languages and can follow switches within a sentence. [ElevenLabs Scribe v2
Realtime](https://elevenlabs.io/docs/overview/models#scribe-v2-realtime) supports
90+. [OpenAI GPT Live Transcribe](https://developers.openai.com/api/docs/models/gpt-live-transcribe)
accepts multiple language hints. These are provider capabilities, and individual
models can perform differently across languages.

## What speech recognition costs

Mirza is MIT licensed and has no app subscription. You need an API key from
one of these speech providers and the provider bills your account. These are
public USD rates or estimates per hour of audio as of **December 22, 2026**.

| Provider | Default model | Approx. USD / audio hour |
| --- | --- | ---: |
| [Soniox](https://soniox.com/pricing) | STT v6 Realtime (`stt-rt-v6`) | $0.12 |
| [ElevenLabs](https://elevenlabs.io/pricing/api) | Scribe v2 Realtime (`scribe_v2_realtime`) | $0.22 |
| [OpenAI](https://developers.openai.com/api/docs/pricing#transcription-models) | GPT Live Transcribe (`gpt-live-transcribe`) | $1.02 |

**Trying it for free:** ElevenLabs' free plan includes 2.5 hours of live
transcription. Soniox is the cheapest of the three but no longer gives free API
credit. OpenAI's API is pay-as-you-go.

Soniox bills for tokens. Actual costs vary with the provider, model, plan,
and options such as custom terms. Optional AI revision and voice tasks may
incur separate text-model charges. Check the provider’s pricing before use.

At the Soniox estimate, 20 hours of audio cost about **$2.40**. At that pace,
200 hours across ten months cost about **$24**. For comparison, [Wispr Flow
Pro](https://wisprflow.ai/pricing) at $15 per month costs $150 across ten months
of monthly billing. If you use 200 hours in one month instead, the Soniox
estimate is still $24 and a month of Wispr Flow Pro is $15. Hex is free and
transcribes on the device. Compare processing models and features as well as price.

## Install

Choose a file from the [latest GitHub release](https://github.com/erfnemati/mirza/releases/latest).

| Platform | Download |
| --- | --- |
| Windows 10 / 11 (x64) | `Mirza-<version>-windows-x64-setup.exe` |
| macOS 11+ (Apple Silicon and Intel) | `Mirza-<version>-macos-universal.dmg` |
| Debian, Ubuntu, Mint | `mirza_*.deb` for AMD64 or ARM64 |
| Fedora, openSUSE | `mirza-*.rpm` for x86_64 or aarch64 |
| Other Linux | `mirza-<version>-linux-<arch>.tar.gz` |
| Android 10+ | `Mirza-<version>-android.apk` |

<details>
<summary>Platform setup and permissions</summary>

- **Windows:** Run the per-user installer. The installer is unsigned, so
  SmartScreen can show a warning. See the release notes for the portable ZIP.
- **macOS:** Drag Mirza into Applications. Under **Privacy & Security** in
  System Settings, choose **Open Anyway** if macOS blocks the first launch. Allow
  **Microphone** and **Accessibility** so Mirza can listen and type.
- **Linux:** Use `sudo apt install ./mirza_*.deb` on Debian or Ubuntu,
  `sudo dnf install ./mirza-*.rpm` on Fedora, or
  `sudo zypper install ./mirza-*.rpm` on openSUSE. For the tarball, extract it
  and run `./install.sh`. Sign out and back in so Mirza can use its virtual keyboard.
  Global shortcuts need KDE Plasma 6 or GNOME 48+. On other desktops, bind
  `mirza toggle` in your desktop’s keyboard settings.
- **Android:** Open the APK on your phone. The
  [install guide](docs/install-android.md) covers Play Protect, restricted
  accessibility settings, and Xiaomi phones.

</details>

## Quick start

1. Open **Mirza** and choose **Speech service** in Settings.
2. Add a key from [Soniox](https://console.soniox.com),
   [OpenAI](https://platform.openai.com/api-keys), or
   [ElevenLabs](https://elevenlabs.io/app/settings/api-keys). Then choose that
   service in the same screen.
3. Open a text box where you want to write. On desktop, press
   <kbd>Ctrl</kbd> + <kbd>Alt</kbd> + <kbd>H</kbd> to start and again to stop,
   or hold <kbd>Ctrl</kbd> + <kbd>Alt</kbd> + <kbd>J</kbd>. Change either in
   **Shortcuts**. On Android, tap the Mirza bubble.
4. If you want, choose a provider for [AI revision](docs/ai-revision.md) or
   connect Google for [voice tasks](docs/voice-tasks.md).

## Privacy

- **Dictation:** Mirza records audio during a dictation or voice task and
  sends it to the speech provider you chose. That provider’s policies apply.
- **AI revision and voice tasks:** Optional features can send the transcript
  to your selected AI provider. Voice tasks also send tasks to your Google
  account and can use list names and date context to interpret the request.
- **Local data:** Your API keys stay in local storage. Desktop recent dictation
  is held in memory. Android recent text is kept in the app’s private storage
  and can be disabled. The voice task queue and recent task data are saved on
  the device so tasks can be retried, edited, or undone.
- **Network settings:** Mirza supports HTTP and SOCKS5 proxies. Windows and
  macOS can use the system proxy when you leave the override empty. With a VPN
  app on your phone, such as v2rayNG, leave Mirza's proxy empty.

## Build from source

Install [Rust](https://rustup.rs). On Linux, you’ll also need the development
packages listed in the [CI workflow](.github/workflows/ci.yml).

```sh
cargo build --release --locked -p mirza -p mirza-panel
```

See the [Android build guide](docs/android-app.md),
[manual test checklist](docs/testing.md), and [MIT license](LICENSE).
