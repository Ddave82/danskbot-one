"""Package exactly the verified files in the website manifest."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root=Path(__file__).resolve().parents[2]
site=root/'web/dist'
manifest=site/'site-manifest.json'
items=json.loads(manifest.read_text())['files']
target=root/'exports/danskbot-one-website.zip'
temporary=target.with_suffix('.new.zip')
seen=set()
with ZipFile(temporary,'w',compression=ZIP_DEFLATED) as archive:
    for item in items:
        path=site/item['path']
        assert path.resolve().is_relative_to(site.resolve())
        assert item['path'] not in seen
        seen.add(item['path'])
        data=path.read_bytes()
        assert len(data)==item['bytes']
        assert hashlib.sha256(data).hexdigest()==item['sha256'],item['path']
        archive.writestr(item['path'],data)
    archive.write(manifest,'site-manifest.json')
with ZipFile(temporary) as archive:
    assert archive.testzip() is None
temporary.replace(target)
print(f'Verified {len(items)+1} files, ZIP {target.stat().st_size/1048576:.2f} MiB')
