"""Check all delivered render files, immutable inputs and review-page links."""
from pathlib import Path
import hashlib,json,struct,zlib,re
R=Path(__file__).resolve().parents[2]
folder=R/'renders/previews/v6_4'
views=['head_34','head_side','head_front','head_neck_detail','neck_chest_detail','full_34']
expected=['danskbot_v6_4_A_'+v+'.png' for v in views]+['danskbot_v6_4_B_head_34.png']+['danskbot_v6_3_matched_6_4_'+v+'.png' for v in ['head_34','head_side','neck_chest_detail']]
report={'renders':{},'immutable_inputs_checked':0}
model_hash=hashlib.sha256((R/'blender/models/danskbot_master_v6_4.blend').read_bytes()).hexdigest()
for name in expected:
 p=folder/name;b=p.read_bytes();assert b[:8]==b'\x89PNG\r\n\x1a\n',name
 w,h,depth,mode=struct.unpack('>IIBB',b[16:26]);assert (w,h)==((1350,1800) if 'full_34' in name else (1800,1800)),name
 assert depth==16 and mode==2,(name,depth,mode)
 offset=8;types=[];compressed=[]
 while offset<len(b):
  n=struct.unpack('>I',b[offset:offset+4])[0];kind=b[offset+4:offset+8];data=b[offset+8:offset+8+n]
  assert zlib.crc32(kind+data)&0xffffffff==struct.unpack('>I',b[offset+8+n:offset+12+n])[0],name
  if kind==b'IDAT':compressed.append(data)
  types.append(kind);offset+=12+n
 assert types[-1]==b'IEND' and len(zlib.decompress(b''.join(compressed)))==h*(1+w*6),name
 report['renders'][name]={'width':w,'height':h,'bit_depth':depth,'sha256':hashlib.sha256(b).hexdigest()}
 if name.startswith('danskbot_v6_4_'):
  meta=json.loads(p.with_suffix('.json').read_text());assert meta['model_sha256']==model_hash,(name,'stale render')
  assert meta['samples']==128 and meta['resolution']==[w,h],name
  report['renders'][name]['render_metadata']=meta
mats=[report['renders']['danskbot_v6_4_'+v+'_head_34.png']['render_metadata'] for v in ['A','B']]
for key in ['camera_position','camera_target','ortho_scale','samples','resolution','model_sha256']:assert mats[0][key]==mats[1][key],key
for manifest in ['revision_6_2_input_hashes.json','revision_6_4_input_hashes.json']:
 for name,digest in json.loads((R/'docs'/manifest).read_text()).items():
  assert hashlib.sha256((R/name).read_bytes()).hexdigest()==digest,name
  report['immutable_inputs_checked']+=1
assert (R/'blender/models/danskbot_master_v6_3.blend').read_bytes()==(R/'blender/models/danskbot_master_v6_3_archive.blend').read_bytes()
page=R/'docs/V6_4_VISUAL_REVIEW.html'
for url in re.findall(r'(?:src|href)="([^"]+)"',page.read_text()):
 if url.startswith('#') or (page.parent/url).resolve()==(R/'renders/previews/validation_v6_4_outputs.json').resolve():continue
 assert (page.parent/url).exists(),url
geo=json.loads((R/'renders/previews/validation_v6_4.json').read_text())
assert hashlib.sha256((R/'blender/models/danskbot_master_v6_4.blend').read_bytes()).hexdigest()==geo['model_sha256']
assert geo['visual_release'] is False and not geo['intersections']
report['model_sha256']=geo['model_sha256'];report['html_local_links_valid']=True;report['visual_release']=False
(R/'renders/previews/validation_v6_4_outputs.json').write_text(json.dumps(report,indent=2))
print(f"Verified {len(expected)} complete 16-bit RGB render files; {report['immutable_inputs_checked']} immutable input entries; archive, model hash and HTML links valid.")
