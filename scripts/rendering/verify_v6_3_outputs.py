from pathlib import Path
import hashlib,json,struct,re
R=Path(__file__).resolve().parents[2];folder=R/'renders/previews/v6_3';images={}
for prefix in ['danskbot_v6_3_','danskbot_v6_2_matched_6_3_']:
 for view in ['head_front','head_side','head_34','head_back','head_visor_detail','full_34','head_seam_detail']:
  p=folder/(prefix+view+'.png');raw=p.read_bytes();assert raw[:8]==b'\x89PNG\r\n\x1a\n';w,h,d=struct.unpack('>IIB',raw[16:25]);assert (w,h,d)==(1125 if view=='full_34' else 1500,1500,16)
  images[p.name]={'width':w,'height':h,'bit_depth':d,'sha256':hashlib.sha256(raw).hexdigest()}
p=R/'docs/V6_3_VISUAL_REVIEW.html'
for ref in re.findall(r'(?:src|href)="([^"]+)"',p.read_text()):assert (p.parent/ref).exists(),ref
v=json.loads((R/'renders/previews/validation_v6_3.json').read_text());assert v['model_sha256']==hashlib.sha256((R/'blender/models/danskbot_master_v6_3.blend').read_bytes()).hexdigest()
assert (R/'blender/models/danskbot_master_v6_2.blend').read_bytes()==(R/'blender/models/danskbot_master_v6_2_archive.blend').read_bytes()
v['images']=images;v['review_links_valid']=True;v['v6_2_archive_identical']=True;v['completion_date']='2026-11-14';(R/'renders/previews/validation_v6_3.json').write_text(json.dumps(v,indent=2)+'\n');print('14 PNG-Dateien, Archiv und Vergleichslinks geprüft')
