# DE/EN implementation and maintenance

## Architecture

This is one static website, built with Python 3.12+ standard library. `scripts/build.py` uses the existing shared DE templates/components and `scripts/i18n.py` renders each configured language. No browser translation service, language cookie, localStorage preference, or client framework is added. English is rendered in the initial HTML; JavaScript only enhances the existing search, gallery, video and lunch controls.

- `locales/config.json`: enabled languages and equivalent page routes. FR and IT are planned, not enabled.
- `locales/de.json`, `locales/en.json`: SEO titles/descriptions, interface copy and runtime messages. DE template text is the source key for EN translations. A missing translation fails the complete build before any generated page is replaced.
- `menu.json`: the only source of the 151 original article names, 153 prices, ingredient descriptions, portions and codes. Names bypass translation. Translate descriptions/categories in the locale catalog; never create a second product list.
- `templates/mittagstisch-menu.json`: shared 12-week rotation, dish-name keys, original descriptions, accompaniments and closure dates. English descriptions are rendered into the EN page from the catalog; names, 192 positions and closure dates stay shared.
- `mittagstisch.js`: one shared Berlin calendar, Saturday rollover, automatic current-day selection, holidays and day/time refresh. Only the date formatting and messages depend on language. No frozen demonstration date is used in the website.
- `data/business.json`: shared contact/address, schema opening hours, lunch prices and offer information. Existing German text literals are bound to these facts after localization. General menu prices remain in `menu.json`.
- Existing CSS, photographs, videos, original templates, and `motion.js` are unchanged. `i18n.css` styles only language links. Media URLs in EN point to the original `/assets/` files.

## Routing and SEO

DE URLs remain unchanged. EN routes are `/en/`, `/en/menu`, `/en/lunch`, `/en/about`, `/en/gallery`, `/en/private-events`, `/en/order`, `/en/contact`, `/en/legal-notice`, `/en/privacy`.

Each document has a self-canonical, reciprocal DE/EN hreflang plus `x-default` pointing to its DE equivalent, localized title/description and Open Graph, Restaurant data sharing one entity ID, and WebPage schema with its language. Sitemap contains 20 URLs and their alternates. Original DE title/description, visible copy, names/prices and image attributes are regression-checked against the Production baseline. Existing inconsistent generated OG metadata is now intentionally aligned with each page's SEO metadata under the approved bilingual SEO scope.

Language links work without JavaScript and keep the equivalent page. With JS, they also carry the current query string and fragment. Internal EN links stay EN; external ordering/Google/social/phone links remain unchanged. The mobile selector is in the existing navigation dialog, with a no-JS fallback. There is no automatic browser-language redirect.

The local server uses the same language route map. Cloudflare Pages serves the committed generated files with its existing root/no-build-command setup. Middleware keeps `locales`, `data`, `docs`, `backups`, source/test directories and the Windows launcher private. No Cloudflare account settings or redirects were changed.

## Updating content

1. Change shared dish names/prices in `menu.json`, or lunch recipes/closures in `templates/mittagstisch-menu.json`. The original names are used identically in all languages.
2. For a changed German description, add the corresponding complete English translation in `locales/en.json`; preserve every ingredient and allergen/additive code.
3. For editorial changes, edit the shared DE template/component and its EN catalog entry. SEO lives only in `locales/*`, avoiding the former competing build.py SEO overrides.
4. Build and run the checks below. Review generated DE/EN files and the diff.
5. Commit generated HTML along with sources. Publishing still requires the owner's separate approval.

The original Espresso & Tiramisu promotional PNG contains German lettering and the price within the image. Its pixels were preserved as required; its accessible HTML heading is English on EN. A future change to that pictured offer/price also requires an approved updated image. Do not silently let the image and shared price diverge. This is the one visual localization exception awaiting owner review; no replacement image was generated.

For FR/IT: add a complete locale catalog, language metadata and all ten route equivalents in config; the existing generator, selectors, server and sitemap iterate the language map. Review translated text lengths and run the same tests. No new media copies or product database are needed.

## Local preview and tests

Windows: unzip the complete archive, install Node.js LTS if absent, double-click `START-PREVIEW.bat`. It starts the existing server on port 8095 and opens Chrome when installed, otherwise the default browser. DE: `http://127.0.0.1:8095/`; EN: `http://127.0.0.1:8095/en/`. Close the server terminal when finished. The Windows launcher was inspected here; this Linux environment cannot execute Windows BAT files.

Alternatively: `PORT=8095 npm start` on Linux/macOS, or `set PORT=8095` followed by `npm start` in Windows Command Prompt. No build is needed for the downloaded preview. Do not double-click individual HTML files because absolute routes require HTTP.

Build: `npm run build` (Python 3.12+).

- `npm run check`: JS syntax, including lunch.
- `npm run test:i18n`: DE preservation, media hashes, metadata/schema/sitemap, menu names/prices/ingredient markers, isolated repeatable build and failure safety; calendar unit tests.
- `npm test`: existing 21 browser checks, updated for approved current functionality.
- `npm run test:ratings`: provider/API/private-file checks.
- `npm run test:i18n:browser`: 180 route/viewport combinations, switching, EN menu/gallery, direct/HEAD/refresh/no-JS routes, lunch date/closure/rollover UI, static ratings.
- `BASELINE_DIR=/path/to/production-snapshot node tests/performance-i18n.cjs`: optional local comparison.

Browser tests require Playwright and a Chromium executable; set `PLAYWRIGHT_MODULE` if the package is installed outside the project. `tests/i18n-browser.cjs` accepts `BROWSER=webkit` when that browser is installed. No claim is made that Chromium mobile emulation is a real iPhone Safari test.

## Durable backup and deployment boundary

All work is committed/pushed only to `codex/alberto-i18n-de-en`. The owner confirmed Production tracks `codex/alberto-premium-v1` and automatic Preview deployments are disabled. Commit messages include `[CF-Pages-Skip]`. No merge/deploy was performed.

A pinned GitHub source-archive URL retains the full implementation independently of this Cloud workspace. `BACKUP.md` records its exact revision, SHA-256 and contents verification. GitHub may change archive compression in future; per-file checksums distinguish a packaging change from changed source content. The local `npm run package:preview` additionally creates a complete ZIP with a file manifest and checksum; it never uploads/deploys and requires a clean committed checkpoint with passing reports. Do not rely solely on temporary workspace links.
