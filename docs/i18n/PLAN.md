# DE/EN implementation and durable checkpoints

Base: `260dd798500871e4f89877b116da8aef55ba61bf` on `codex/alberto-premium-v1`.
Work branch: `codex/alberto-i18n-de-en` only. No merge or deployment authorized.

## Deployment gate

On 2 December 2026 the owner confirmed saved Cloudflare settings: Production branch `codex/alberto-premium-v1`, automatic Production deployments enabled, Preview branch deployments **None**. The account configuration was confirmed by the owner; it was not independently read through Cloudflare API. GitHub reports push permission. No GitHub Actions workflows were present in the base tree.

## Required invariants

Keep all DE public URLs, approved DE content, layout, fonts, media, animations and functionality. Names of every menu/lunch item, prices and allergen codes stay shared and identical. Translate descriptions, ingredients, categories and interface text only. Keep the 12-week calendar, Europe/Berlin time, Saturday rollover, holidays, closures and launch exception unchanged. Share business facts and media between languages.

Generate static DE and EN HTML at build time. EN uses `/en/`; language links retain the equivalent page. Prepare locale configuration for future FR/IT without enabling them now. Add per-language canonical/hreflang, metadata, sitemap, structured data and Open Graph. No external translation service or heavy client library.

## Checkpoints

1. Baseline and technical foundation / pilot.
2. Full content translation, shared menu and lunch data, dynamic interface.
3. Functional, SEO, content, responsive and performance tests; review legacy failures.
4. Full reviewable preview, test report and downloadable archive with SHA-256 stored in GitHub.

Commit and push each completed checkpoint. Verify the remote SHA and that Production has not moved. Keep reports and fixtures in this repository. Local workspace download links are supplemental, never the only backup. Before any final merge, recheck the current production baseline and obtain separate owner approval.
