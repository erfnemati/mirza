# Mirza marketing review

The proposed update includes the README, desktop settings, recent dictation search, and a static product site. See [market research](marketing-research.md) and [site design](marketing-design-plan.md) for the evidence and design decisions.

## Review the change

- Open the product site preview. Watch the hero cycle through three captions, inspect the app logos and switch languages from the flag menu. Each language has its own page and three recordings. Press Play to fill the demo output. Find the credit to Ali Omidvar in About.
- Review the provider counts, prices and comparison sources on the site and in the README. The speech settings image comes from the native Linux Mirza window on a virtual display. The separate Recent text image uses synthetic transcripts rendered by the desktop frontend.
- In the desktop app, open Shortcuts and dictate into the practice field with your assigned hotkey. Then open Recent text, use Ctrl+F or Command+F, find a phrase from the original or revised text, and try Copy. This recording check needs a real desktop session and a working speech service.

## Checks on the development server

Formatting and Clippy passed, along with 139 Rust tests. Browser checks exercised the desktop frontend with synthetic settings and transcripts, including the practice field, keyboard search, right-to-left text, copy and clear. The native Linux settings window was built and opened. No provider account was used for the screenshot.

Earlier checks decoded all 48 Soniox clips and matched them against their timing files and source scripts. The 48 tracks total 14.4 minutes and 5.20 MB. The browser requests audio on demand. Download checks used public release metadata and a blocked release request. Actual live transcription, device installation and review by native speakers remain manual checks.

The Chromium review covered all 16 language paths and the flag menu at 320 pixels, right-to-left layout, translated navigation without JavaScript, the hero loop and its motion controls, the app icons, output during Persian dictation playback and the final revised result. The site was also tested under the GitHub Pages project subpath.

## Publish

The Pages publishing source is GitHub Actions. The `github-pages` environment allows deployments from `develop`. See [GitHub's Pages configuration guide](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).

Merge site changes into `develop` through a PR. A change to the static site, its build script or the Pages workflow builds and deploys `target/product-site/` to the repository’s Pages URL. Check the English root, a localized URL and a download route after deployment. The site resolves downloads from the latest published release and uses the release page as a fallback.

Build and open the site locally with Python.

```sh
python3 scripts/dev/build-product-site.py
python3 -m http.server 3295 --bind 127.0.0.1 --directory target/product-site
```

The flag artwork comes from flag-icons. App artwork comes from SVG Logos, vscode-icons and Google’s Docs product icon. Brand names and artwork identify examples of apps where people write. [flag-icons](https://github.com/lipis/flag-icons) · [SVG Logos](https://github.com/gilbarbara/logos) · [vscode-icons](https://github.com/vscode-icons/vscode-icons) · [Google Docs icon](https://www.gstatic.com/images/branding/product/1x/docs_2020q4_48dp.png)
