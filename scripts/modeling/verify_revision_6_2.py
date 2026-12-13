"""Static V6.2 preservation, shell and targeted collision audit."""
import bpy,bmesh,json,hashlib,math,struct,argparse,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parents[2]
manifest=json.loads((R/'docs/revision_6_2_input_hashes.json').read_text())
for f,h in manifest.items():assert hashlib.sha256((R/f).read_bytes()).hexdigest()==h,f
allowed={'Shoulder_Cap_L','Shoulder_Cap_R','Shoulder_Underlay_L','Shoulder_Underlay_R','Shoulder_Joint_L','Shoulder_Joint_R','Pelvis_Front_Panel','Pelvis_Back_Panel','Pelvis_Side_L','Pelvis_Side_R','Waist_Flexure','Hip_L','Hip_R'}
def signature():
 dg=bpy.context.evaluated_depsgraph_get();out={}
 for ob in bpy.context.scene.objects:
  if ob.type!='MESH' or ob.name in allowed or ob.name.startswith('V6_2_'):continue
  ev=ob.evaluated_get(dg);me=ev.to_mesh();data={'v':[tuple(round(c,7) for c in ev.matrix_world@v.co) for v in me.vertices],'f':[list(p.vertices) for p in me.polygons],'m':[m.name if m else None for m in ob.data.materials],'parent':ob.parent.name if ob.parent else None};out[ob.name]=hashlib.sha256(json.dumps(data).encode()).hexdigest();ev.to_mesh_clear()
 return out
def setup():
 s=bpy.context.scene
 return {'cameras':{o.name:[list(r) for r in o.matrix_world]+[[o.data.ortho_scale]] for o in s.objects if o.type=='CAMERA'},'lights':{o.name:{'matrix':[list(r) for r in o.matrix_world],'energy':o.data.energy,'color':list(o.data.color),'size':getattr(o.data,'size',None)} for o in s.objects if o.type=='LIGHT'},'color':[s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure,s.view_settings.gamma]}
bpy.ops.wm.open_mainfile(filepath=str(R/'blender/models/danskbot_master_v6_1_archive.blend'));before=signature();before_setup=setup()
bpy.ops.wm.open_mainfile(filepath=str(R/'blender/models/danskbot_master_v6_2.blend'));after=signature();assert before==after,[n for n in before if before[n]!=after.get(n)];assert setup()==before_setup
s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();names=json.loads(s['V6_2_components']);topology={};trees={}
for name in names+['Pelvis_Frame','Upper_Arm_L','Upper_Arm_R','Thigh_L','Thigh_R']:
 ob=bpy.data.objects[name];ev=ob.evaluated_get(dg);me=ev.to_mesh();bm=bmesh.new();bm.from_mesh(me)
 topology[name]={'vertices':len(me.vertices),'manifold':all(e.is_manifold for e in bm.edges),'winding':all(e.is_contiguous for e in bm.edges),'volume':bm.calc_volume(signed=True),'finite':all(math.isfinite(c) for v in me.vertices for c in v.co)}
 trees[name]=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(f.vertices) for f in me.polygons],epsilon=.000001);bm.free();ev.to_mesh_clear()
pairs=[]
for panel in ['Pelvis_Front_Panel','Pelvis_Back_Panel','Pelvis_Side_L','Pelvis_Side_R']:
 for body in ['Pelvis_Frame','Waist_Flexure','Hip_L','Hip_R','Thigh_L','Thigh_R']:pairs.append((panel,body))
for suffix in ['L','R']:
 for shell in ['Shoulder_Cap_','Shoulder_Underlay_']:
  for body in ['Shoulder_Joint_','Upper_Arm_']:pairs.append((shell+suffix,body+suffix))
for name in names:
 if name.startswith('V6_2_Hip_V_Seal_'):
  for body in ['Pelvis_Front_Panel','Pelvis_Back_Panel','Pelvis_Side_L','Pelvis_Side_R','Pelvis_Frame','Hip_L','Hip_R','Thigh_L','Thigh_R']:pairs.append((name,body))
collisions={a+' / '+b:len(trees[a].overlap(trees[b])) for a,b in pairs}
result={'blender':bpy.app.version_string,'model_sha256':hashlib.sha256((R/'blender/models/danskbot_master_v6_2.blend').read_bytes()).hexdigest(),'protected_inputs':len(manifest),'inputs_unchanged':True,'preserved_objects':len(before),'preserved_signatures':before,'identical_camera_light_color':True,'topology':topology,'targeted_static_intersections':collisions,'visual_release':False}
(R/'renders/previews/validation_v6_2.json').write_text(json.dumps(result,indent=2)+'\n')
print('TOPOLOGY',json.dumps(topology));print('COLLISIONS',json.dumps({k:v for k,v in collisions.items() if v}));print('PRESERVED',len(before));assert all(t['manifold'] and t['winding'] and t['finite'] and t['volume']>0 for n,t in topology.items() if n in names)
