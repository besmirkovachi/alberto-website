# Backup DE/EN i verifikuar në GitHub

Snapshot-i i plotë: `12533d76d11838566ff5b57b90fc48df0983302e` në branch-in `codex/alberto-i18n-de-en`.

[Shkarko ZIP-in e plotë nga GitHub](https://github.com/besmirkovachi/alberto-website/archive/12533d76d11838566ff5b57b90fc48df0983302e.zip) — 39,752,651 bytes.

SHA-256 i arkivit të shkarkuar dhe verifikuar:

```
a08f7c5f0091b1692feb9d7b726a7999ade6d8e4c5d8a1e61665930c9ff4b507
```

U kontrolluan CRC-ja dhe përmbajtja e të gjithë 293 skedarëve kundrejt snapshot-it lokal të commit-uar. Emrat, madhësia dhe checksum-et ruhen në [SNAPSHOT.json](SNAPSHOT.json). Ky link lidhet me commit-in e fiksuar dhe nuk varet nga jetëgjatësia e ambientit Cloud.

Në Windows: shkarko ZIP-in, **Extract All**, hap dosjen e nxjerrë dhe bëj dy klikime te `START-PREVIEW.bat`. Nevojitet Node.js LTS. Serveri lokal përdor portën 8095; DE hapet te `/`, EN te `/en/`. Mbyll dritaren e serverit pasi të përfundosh. Hapja e preview-t nuk bën push apo publikim.

GitHub mund ta ndryshojë mënyrën e kompresimit të arkivave në të ardhmen. Në atë rast SHA-256 i ZIP-it mund të ndryshojë, ndërsa checksum-et e skedarëve në manifest lejojnë verifikimin e përmbajtjes së pandryshuar.

ZIP-i lokal shtesë `Alberto-DE-EN-Preview.zip` ka edhe `SOURCE-MANIFEST.json` brenda. SHA-256 i tij:

```
249810a8faada26c9c6c5ace9c47c85153977164aebca1d5e05d8a457ef2ee03
```

Ky arkiv lokal ndryshon nga arkivi automatik i GitHub nga paketimi dhe manifesti shtesë. Burimi i website-it është i njëjti snapshot. Kopja e qëndrueshme është ajo në GitHub.

Commit-i pas këtij snapshot-i përditëson vetëm këtë dokument dhe manifestin e verifikimit; nuk ndryshon website-in. Production mbetet `260dd798500871e4f89877b116da8aef55ba61bf`. Nuk u bë merge ose deployment.
