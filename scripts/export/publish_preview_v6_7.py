"""Refresh only the local static preview, after all Cycles renders exist."""
from pathlib import Path
import hashlib
import json
import shutil
import struct
import subprocess
import re
import os

root=Path(__file__).resolve().parents[2]
src=root/'web/v6_7'
dst=root/'web/dist'
images=dst/'images/v67'
images.mkdir(parents=True,exist_ok=True)
views=['head','profile','face','hero','front','side','back','portrait','knee','open']
sources={}
for view in views:
    version='v6_7' if view=='head' else 'v6_7_1'
    path=root/'renders/previews'/version/('danskbot_v6_7_'+view+'.png')
    raw=path.read_bytes()
    assert raw[:8]==b'\x89PNG\r\n\x1a\n' and raw[-8:-4]==b'IEND'
    width,height=struct.unpack('>II',raw[16:24])
    assert height>=960 and width>=500
    if view!='open':
        data=json.loads(path.with_suffix('.json').read_text())
        assert data['sha256']==hashlib.sha256(raw).hexdigest()
    sources[view]=path
for view,path in sources.items():
    tmp=images/(view+'.new.jpg')
    subprocess.run(['sips','-s','format','jpeg','-s','formatOptions','94',str(path),'--out',str(tmp)],check=True,stdout=subprocess.DEVNULL)
    os.replace(tmp,images/(view+'.jpg'))
page=(src/'index.html').read_text()
assert all((dst/f).is_file() for f in re.findall('src="(images/[^"]+)"',page))
assert set(re.findall('data-(?:view|photo)="([^"]+)"',page))<=set(views)
subprocess.run(['node','--check',str(src/'app.js')],check=True)
for f in ['style.css','app.js','index.html']:
    tmp=dst/(f+'.new')
    shutil.copyfile(src/f,tmp)
    os.replace(tmp,dst/f)
print('Verified and published locally:',', '.join(views))
