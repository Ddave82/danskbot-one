from pathlib import Path
import json,struct,hashlib,re
R=Path(__file__).resolve().parents[2];folder=R/'renders/previews/v6_2';images={}
for prefix,clay in [('danskbot_v6_2_clay_',True),('danskbot_v6_2_material_',False),('danskbot_v6_1_matched_6_2_material_',False)]:
 for view in ['front','side','back','hero_34','shoulder_detail','waist_pelvis']:
  p=folder/(prefix+view+'.png');raw=p.read_bytes();assert raw[:8]==b'\x89PNG\r\n\x1a\n';w,h,d=struct.unpack('>IIB',raw[16:25]);size=800 if clay else 1500
  assert (w,h,d)==(int(size*.75) if view in ['front','side','back','hero_34'] else size,size,8 if clay else 16),(p,w,h,d)
  images[p.name]={'width':w,'height':h,'depth':d,'sha256':hashlib.sha256(raw).hexdigest()}
p=R/'docs/V6_2_VISUAL_REVIEW.html';s=p.read_text()
for ref in re.findall(r'(?:href|src)="([^"]+)"',s):
 if ref.startswith('#'):assert f'id="{ref[1:]}"' in s
 else:assert (p.parent/ref).exists(),ref
v=json.loads((R/'renders/previews/validation_v6_2.json').read_text());assert v['model_sha256']==hashlib.sha256((R/'blender/models/danskbot_master_v6_2.blend').read_bytes()).hexdigest()
v['images']=images;v['review_local_links_checked']=True;v['completion_date']='2026-11-12'
(R/'renders/previews/validation_v6_2.json').write_text(json.dumps(v,indent=2)+'\n');print('18 PNGs und alle lokalen Vergleichslinks geprüft.')
