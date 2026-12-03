#!/usr/bin/env python3
"""Package the complete reviewed DE/EN source and static preview; never deploy."""
from pathlib import Path
import hashlib
import json
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'artifacts' / 'Alberto-DE-EN-Preview.zip'
for name in ['current-browser.json', 'current-i18n-browser.json']:
    report = json.loads((ROOT / 'docs/i18n' / name).read_text())
    if report['failures'] or not report['passed']:
        raise SystemExit(f'{name}: resolve test failures before packaging.')
if subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT).strip():
    raise SystemExit('Commit the reviewed checkpoint before packaging, so the archive has a durable source revision.')
revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
files = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0')
files = sorted(x for x in files if x and not x.startswith(('artifacts/', 'backups/', '.env')))
manifest = {'revision': revision, 'branch': 'codex/alberto-i18n-de-en', 'entry_de': '/', 'entry_en': '/en/', 'published': False,
            'sha256': {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in files}}
OUT.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(OUT, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
    for name in files:
        info = zipfile.ZipInfo(name, (2026, 12, 3, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        archive.writestr(info, (ROOT / name).read_bytes())
    info = zipfile.ZipInfo('SOURCE-MANIFEST.json', (2026, 12, 3, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    archive.writestr(info, json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
with zipfile.ZipFile(OUT) as archive:
    assert archive.testzip() is None
    for name, digest in manifest['sha256'].items():
        assert hashlib.sha256(archive.read(name)).hexdigest() == digest, name
digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
OUT.with_suffix('.zip.sha256').write_text(f'{digest}  {OUT.name}\n')
print(json.dumps({'archive': str(OUT), 'bytes': OUT.stat().st_size, 'files': len(files), 'revision': revision, 'sha256': digest}))
