"""Check V6.5 deliveries and immutable predecessors, including full PNG decode."""
from pathlib import Path
import hashlib,json,struct,zlib,re
R=Path(__file__).resolve().parents[2];folder=R/'renders/previews/v6_5'
views=['head_34','head_side','head_front','crown_detail','shell_detail','full_34']
expected=['danskbot_v6_5_B_'+v+'.png' for v in views]+['danskbot_v6_4_B_matched_6_5_'+v+'.png' for v in ['crown_detail','shell_detail']]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
model_hash=sha(R/'blender/models/danskbot_master_v6_5.blend');archive_hash=sha(R/'blender/models/danskbot_master_v6_4_archive.blend')
report={'renders':{},'material_selection':'B approved by user','neck_form':'V6.4 approved and preserved','finish_visual_release':False,'immutable_entries_checked':0}
for name in expected:
 p=folder/name;b=p.read_bytes();assert b[:8]==b'\x89PNG\r\n\x1a\n'
 w,h,depth,mode=struct.unpack('>IIBB',b[16:26]);assert (w,h)==((1350,1800) if 'full_34' in name else (1800,1800));assert (depth,mode)==(16,2)
 offset=8;chunks=[];compressed=[]
 while offset<len(b):
  length=struct.unpack('>I',b[offset:offset+4])[0];kind=b[offset+4:offset+8];data=b[offset+8:offset+8+length]
  assert zlib.crc32(kind+data)&0xffffffff==struct.unpack('>I',b[offset+8+length:offset+12+length])[0]
  if kind==b'IDAT':compressed.append(data)
  chunks.append(kind);offset+=12+length
 assert chunks[-1]==b'IEND' and len(zlib.decompress(b''.join(compressed)))==h*(1+w*6)
 meta=json.loads(p.with_suffix('.json').read_text());assert meta['model_sha256']==(archive_hash if 'matched' in name else model_hash)
 assert meta['samples']==128 and meta['resolution']==[w,h] and meta['material']=='B'
 report['renders'][name]={'width':w,'height':h,'bit_depth':depth,'sha256':sha(p),'render_metadata':meta}
for view in ['crown_detail','shell_detail']:
 before=report['renders']['danskbot_v6_4_B_matched_6_5_'+view+'.png']['render_metadata'];after=report['renders']['danskbot_v6_5_B_'+view+'.png']['render_metadata']
 for key in ['camera_position','camera_target','ortho_scale','samples','resolution','material']:assert before[key]==after[key],key
for manifest in ['revision_6_2_input_hashes.json','revision_6_4_input_hashes.json','revision_6_5_input_hashes.json']:
 for name,digest in json.loads((R/'docs'/manifest).read_text()).items():
  assert sha(R/name)==digest,name;report['immutable_entries_checked']+=1
assert sha(R/'blender/models/danskbot_master_v6_4.blend')==archive_hash
page=R/'docs/V6_5_VISUAL_REVIEW.html';output=R/'renders/previews/validation_v6_5_outputs.json'
for url in re.findall(r'(?:src|href)="([^"]+)"',page.read_text()):
 if url.startswith('#') or (page.parent/url).resolve()==output.resolve():continue
 assert (page.parent/url).exists(),url
geometry=json.loads((R/'renders/previews/validation_v6_5.json').read_text());assert geometry['model_sha256']==model_hash and not geometry['static_intersections']
assert all(r['nonadjacent_self_intersections']==0 for r in geometry['components'].values())
report['model_sha256']=model_hash;report['local_review_links_valid']=True
output.write_text(json.dumps(report,indent=2))
print(f"PASS: {len(expected)} complete 16-bit renders, matched B comparisons, current model hashes, {report['immutable_entries_checked']} immutable entries and review links.")
