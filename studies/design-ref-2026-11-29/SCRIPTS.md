# Rebuild this offline study

The generated `index.html` opens directly in a browser. Keep the repository's directory structure so its links to `../../references/images/` continue to work.

From the repository root, install the thumbnail dependency and rebuild:

```sh
python -m pip install -r requirements.txt
python studies/design-ref-2026-11-29/build_gallery.py
```

The builder reads `manifest.json`, all five Markdown reports and `image-observations.json`. It reuses existing thumbnails, creates missing thumbnails, renders the complete offline gallery and checks every local `href`/`src`. Its validation result is saved as `gallery-validation.json`. It does not modify the original reference images.

For optional desktop/mobile rendering and filter checks, use Node.js 22 or newer and an installed Chrome, Chromium or Edge:

```sh
node studies/design-ref-2026-11-29/verify_gallery.mjs
```

The verifier detects common browser locations on Windows, macOS and Linux. Set `CHROME_PATH` to the full browser executable path to override detection. `CHROME_NO_SANDBOX=1` is available for environments that specifically require that launch mode. The verifier saves three screenshots and `gallery-browser-validation.json` alongside the study; its temporary browser profile is removed after the check.

All gallery assets are local. No web server, external scripts, remote fonts or network connection are needed to read the study.
