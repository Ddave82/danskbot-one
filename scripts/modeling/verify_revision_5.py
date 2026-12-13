"""Reopen V5 and validate archive preservation, shell integrity and deliverables."""
from pathlib import Path
import hashlib
import json
import math
import struct
import bpy
import bmesh

ROOT=Path(__file__).resolve().parents[2]
manifest=json.loads((ROOT/'docs/revision_5_input_hashes.json').read_text())
for path,digest in manifest.items():
    assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blender/models/danskbot_master_v5.blend'))
s=bpy.context.scene
names=json.loads(s['Resurfaced_components'])
for name in names:
    ob=bpy.data.objects[name]
    assert not any(m.type=='SUBSURF' for m in ob.modifiers),name
    bm=bmesh.new();bm.from_mesh(ob.data)
    assert all(e.is_manifold for e in bm.edges),('open resurfaced shell',name)
    assert bm.calc_volume(signed=True)>0,('inverted shell',name)
    bm.free()
    assert all(math.isfinite(c) for v in ob.data.vertices for c in v.co),name
lid=bpy.data.objects['Chest_Service_Hatch']
assert bpy.data.objects['Dannebrog'].parent==lid
assert any(m.type=='SOLIDIFY' and abs(m.thickness-.002)<1e-6 for m in lid.modifiers)
assert bpy.data.objects.get('Service_Hatch_Recess')
assert not bpy.data.objects.get('Service_Hatch_Shadow_Gap')
for suffix in ['L','R']:
    assert bpy.data.objects.get('Shoulder_Cap_'+suffix)
    assert bpy.data.objects.get('Shoulder_Rim_'+suffix)
images={}
for view in ['head_34','head_front','head_side','bust','chest_side','front','hero_34']:
    path=ROOT/f'renders/previews/danskbot_v5_{view}.png'
    data=path.read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n'
    w,h,depth=struct.unpack('>IIB',data[16:25])
    assert (w,h)==((1125,1500) if view in {'front','hero_34'} else (1500,1500)),view
    assert depth==16
    images[view]={'width':w,'height':h,'bit_depth':depth}
result={'blender':bpy.app.version_string,'input_hashes_preserved':True,'closed_outward_resurfaced_meshes':len(names),'lid_wall_m':.002,'target_gap_m':lid['Gap_target_m'],'flag_parented':True,'images':images,'visual_approval':'pending'}
(ROOT/'renders/previews/validation_v5.json').write_text(json.dumps(result,indent=2)+'\n')
print('V5_VALIDATED',json.dumps(result))
