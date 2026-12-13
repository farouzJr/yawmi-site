# Yawmi | يومي — 1.2.1 preview

A bilingual, local-first daily schedule designer. No sign-in. Soft Lavender UI, an original SVG illustration, 12 refined print themes, direct PDF/PNG download, editable export data, and JSON backup.

## Run

Open `index.html` in a modern browser, or preferably serve the project over HTTP:

```sh
python -m http.server 8000
```

Open `http://localhost:8000`. There are no required build dependencies. The optional font and deployment setup scripts require Python 3 and internet access. The core app is HTML, CSS and JavaScript. The separate single-file preview is for quick local use, not for deployment.

## Deploy on Vercel (recommended)

1. Create a GitHub repository and commit the contents of this folder (not the outer ZIP folder).
2. Import that repository into Vercel. Framework preset: Other. Leave build command unset, and use the project root as the static output (if asked, specify `.`).
3. Deploy. The planner works without server credentials.
4. For global public counts, open Vercel Marketplace > [Upstash for Redis](https://vercel.com/marketplace/upstash/upstash-kv), choose the free plan if available, create a dedicated database and connect it to the Yawmi project. The API supports the automatically injected `KV_REST_API_URL` and `KV_REST_API_TOKEN`, or the original `UPSTASH_REDIS_REST_URL` and `UPSTASH_REDIS_REST_TOKEN` pair. Use production credentials only for production; use a separate database for preview testing if needed. Redeploy after connecting. Do not put these secrets in app.js or commit them.
5. The footer already links to [Farouz](https://farouz.me/) the [GitHub repository](https://github.com/farouzJr/yawmi-site), and [Trackz](https://trackz.space/) for study-time tracking. Edit the footer in `index.html` if any URL changes.

The `/api/counters` serverless function counts visits once per session identifier (24-hour deduplication) and nonempty schedules on PDF/PNG export (one-year deduplication). The numbers are approximate, not unique people or proof of completed downloads. They are not fabricated if the backend is disconnected. The endpoint uses atomic Redis operations, origin checking, strict payload validation and hourly per-network rate limits (30 visits / 90 plans). Network identifiers are HMAC-hashed with a daily salt; rate keys expire after one hour. Set COUNTER_HASH_SECRET optionally. Limits reduce abuse but are not bot-proof and have not been tested against a real Redis instance.

## GitHub Pages

Publish the root of the repository using Pages. All core functionality works as a static site, including the original file import. Vercel serverless counters are not available on Pages; connect a separately hosted API if you want shared counts there. Relative paths support repo subpaths. Never place secret credentials in static files.

## Data and export

- `localStorage` stores schedules and settings per browser origin; no server receives schedule contents. JSON backup is recommended. The old HTML file and new website have different storage origins; automatic migration only applies if the old key is accessible from the same origin.
- The service worker caches the app shell on HTTPS/localhost. Offline font availability depends on caching. Manrope and IBM Plex Sans Arabic use Google Fonts fallback until self-hosted assets are fetched. Run `python scripts/fetch-fonts.py` on an internet-connected machine before deployment, then commit `fonts/`, `fonts.css` and `font-cache.json`. The script downloads the original WOFF2 subsets and upstream OFL licenses; the service worker precaches the local font assets. No font binaries are included in this ZIP. The optional external-file extraction downloads code and OCR models on demand.
- Paper language is independent of interface language. 24-hour input; Arabic ranges start on the right. No forced footer/watermark or unscheduled-hours field on exported sheets.
- A4 PNG: 2480 × 3508 with 300 DPI metadata. A5, Letter, and a 1080 × 1920 phone layout are also available. Multipage PNG export downloads one image per page; the browser may prompt to allow multiple downloads. PDF is a 300-DPI raster PDF for reliable Arabic shaping, not selectable text. The Text PDF / Print button uses the same layout engine to generate vector SVG shapes and real text; select Save as PDF in the browser print dialog (A4 or selected size, margins none, headers/footers off). This produces selectable/searchable text in tested Chromium. Unlike direct PDF, native printing does not preserve the embedded Yawmi data. Use direct PDF if exact re-import is important.
- Editable PNG contains a Yawmi iTXt chunk. Editable PDF has an embedded JSON attachment and a Yawmi marker. Re-import the original file to restore its content and print settings. Editing/optimizing files in third-party software or social apps can strip this metadata. Turn off editable export if sharing sensitive notes (including hidden notes).
- External PDF/image extraction is experimental. It uses PDF.js and Tesseract.js from CDNs, operates in the browser and requires internet on first use. The first ten PDF pages are processed. OCR can misread Arabic, mixed layouts, or times; review and edit the text before applying. Parser recognizes Arabic/Persian digits, common 12-hour suffixes, 24-hour times and split lines; invalid rows trigger a warning and conflicts are rejected. A manual review/import fallback works without OCR. External imports restore text and time ranges, not the original design.
- Same-day time ranges only, no overnight tasks. The app detects overlaps on entry. Multiple schedules on the same date are represented as one plan per date. Settings are global in the browser and saved inside individual editable exports.

## New in 1.2

- Undo/redo for recent changes (60 snapshots, with typed title/note coalescing); Ctrl/Cmd+Z, Ctrl/Cmd+Shift+Z or Ctrl+Y outside text inputs; Alt+N focuses new task. History is temporary, not persisted.
- Drag handle on desktop and up/down controls on mobile: reorders tasks in an interval while preserving each duration and the gaps in their original slots. Recalculates time ranges; no overlap introduced.
- Share links encode the full schedule and preferences in a URL fragment, without a database. Hosted HTTP(S) only; no encryption, and anyone with the link can read it. A privacy warning appears before copying; import requires confirmation. Long plans should use editable files or JSON.
- Refined paper accents (Blueprint, Ink, Botanical, Lavender, Rose, Focus), better spacing/touch targets, same 12 layouts. No forced printed footer or unscheduled-time counter.
- Open Graph/social image (1200x630), description, language variants and optional canonical/sitemap/robots setup. After selecting the actual deployment URL, run `python scripts/set-site-url.py https://YOUR-DOMAIN/` (replace with your real URL, including repository subpath if needed). This sets absolute OG image and canonical links. No domain is assumed.
- Existing footer retains https://farouz.me/ and https://github.com/farouzJr/yawmi-site.

## Verification

Chromium automated tests with injected local assets: adding tasks, undo/redo, rescheduling with arrow controls, Arabic and AM/PM parsing, mocked storage, payload encoding roundtrip, PDF/PNG downloads and re-import, real text PDF via native print pipeline, 12 theme cards, Arabic/English layout without horizontal overflow at 320, 360, 390, 768, 1024 and 1440 CSS px. `pdftotext` extracted mixed Arabic/English from the generated vector PDF; A4 page size and rendered appearance checked. Node syntax checks for client, service worker and counter API. Python scripts compile.

Environment restrictions prevented live navigation and real external font downloads, Redis, remote OCR, live shared-link navigation, offline/PWA install and Safari/Android/iOS hardware tests. These remain release checks; the direct raster PDF remains as a reliable fallback. Font download script must be run online and site URL configured before full public launch. Do not describe the live service as deployed until Vercel/Pages setup is completed.

## 1.2.1 update

Bilingual Trackz footer link, support for the native Vercel Marketplace Redis credential names, and a bumped service worker cache version. The changes were checked locally with mocked Redis requests; live integration is not verified. Existing local font assets and deployment-specific SEO settings should be preserved when applying the update.
