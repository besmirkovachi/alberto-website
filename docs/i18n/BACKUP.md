# Backup i qëndrueshëm i DE/EN

Kodi ruhet në GitHub në `codex/alberto-i18n-de-en`; branch-i Production mbetet i paprekur.

Për çdo commit të ruajtur, arkivi i plotë mund të shkarkohet nga:
`https://github.com/besmirkovachi/alberto-website/archive/<COMMIT-SHA>.zip`

Pas shkarkimit, përdor **Extract All** dhe hap `START-PREVIEW.bat` nga dosja e nxjerrë. Nevojitet Node.js LTS. Faqet DE/EN hapen në portën lokale 8095.

`npm run package:preview` krijon gjithashtu një ZIP lokal me `SOURCE-MANIFEST.json` dhe checksum SHA-256. Ky proces nuk publikon asgjë.

Identifikuesi i snapshot-it përfundimtar, linku i fiksuar dhe checksum-i i ZIP-it të shkarkuar nga GitHub regjistrohen në versionin përfundimtar të këtij dokumenti pas commit/push dhe verifikimit të arkivit. Versioni i fundit i dokumentit gjendet te:
https://github.com/besmirkovachi/alberto-website/blob/codex/alberto-i18n-de-en/docs/i18n/BACKUP.md
