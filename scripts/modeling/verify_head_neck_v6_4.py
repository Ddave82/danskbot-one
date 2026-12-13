"""Validate V6.4 scope, manifold surfaces and measured intersections."""
import bpy,bmesh,json,hashlib,itertools
from pathlib import Path
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parents[2]
def snapshot():
 dg=bpy.context.evaluated_depsgraph_get();out={}
 for o in bpy.context.scene.objects:
  if o.type not in ['MESH','CURVE'] or o.name=='Neck' or o.name.startswith('Neck_Segment_Seam') or o.name.startswith('V6_4_'):continue
  e=o.evaluated_get(dg);me=e.to_mesh()
  out[o.name]={'vertices':[tuple(e.matrix_world@v.co) for v in me.vertices],'faces':[tuple(f.vertices) for f in me.polygons],'materials':[m.name for m in me.materials] if o.name!='Head_Crown' else []}
  e.to_mesh_clear()
 return out

def studio():
 s=bpy.context.scene
 return repr(([(o.name,tuple(tuple(r) for r in o.matrix_world),o.data.energy,tuple(o.data.color),getattr(o.data,'size',None)) for o in s.objects if o.type=='LIGHT'],s.world.node_tree.nodes['Background'].inputs[0].default_value[:],s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure))
bpy.ops.wm.open_mainfile(filepath=str(R/'blender/models/danskbot_master_v6_3_archive.blend'));old=snapshot();light=studio()
bpy.ops.wm.open_mainfile(filepath=str(R/'blender/models/danskbot_master_v6_4.blend'));new=snapshot()
assert old.keys()==new.keys();delta=0
for name,d in old.items():
 n=new[name];assert d['faces']==n['faces'] and d['materials']==n['materials'],name
 assert len(d['vertices'])==len(n['vertices']),name
 diff=max(abs(a-b) for u,v in zip(d['vertices'],n['vertices']) for a,b in zip(u,v));delta=max(delta,diff)
 assert diff<1e-6,(name,diff)
assert light==studio()
assert bpy.data.objects['Head_Crown'].parent.name=='Head_Cover_Lift_Anchor'
assert bpy.data.objects['Head_Cover_Lift_Anchor'].parent.name=='V6_4_Head_Tilt_Anchor'
assert bpy.data.objects['V6_4_Head_Tilt_Anchor'].parent.name=='V6_4_Head_Yaw_Anchor'
assert bpy.data.objects['Head_Crown'].data.materials[0].name=='V6_4_Warm_Titanium_Grey'
assert bpy.data.materials.get('V6_4_Soft_Graphite_Pearl')
newnames=[o.name for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('V6_4_')]
out={'protected_objects':len(old),'maximum_world_vertex_delta_m':delta,'unchanged_studio':True,'crown_lift_anchor_preserved':True,'preview_material':'A — Warm Titanium Grey (proposal only)','visual_release':False,'components':{},'intersections':{}}
dg=bpy.context.evaluated_depsgraph_get();trees={}
for o in bpy.context.scene.objects:
 if o.type!='MESH':continue
 e=o.evaluated_get(dg);m=e.to_mesh()
 if o.name in newnames or o.name=='Head_Crown':
  bm=bmesh.new();bm.from_mesh(m);q={'boundary_edges':sum(x.is_boundary for x in bm.edges),'nonmanifold_edges':sum(not x.is_manifold for x in bm.edges),'consistent_winding':all(x.is_contiguous for x in bm.edges),'signed_volume':bm.calc_volume(signed=True)};bm.free();out['components'][o.name]=q
  assert q['nonmanifold_edges']==0 and q['consistent_winding'] and q['signed_volume']>0,(o.name,q)
 trees[o.name]=BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],[tuple(f.vertices) for f in m.polygons]);e.to_mesh_clear()
for name in newnames:
 for other in trees:
  if other==name or other.startswith('Studio'):continue
  hits=len(trees[name].overlap(trees[other]))
  if hits:out['intersections'][name+' / '+other]=hits
assert not out['intersections'],out['intersections']
out['model_sha256']=hashlib.sha256((R/'blender/models/danskbot_master_v6_4.blend').read_bytes()).hexdigest()
out['archive_byte_identical']=(R/'blender/models/danskbot_master_v6_3.blend').read_bytes()==(R/'blender/models/danskbot_master_v6_3_archive.blend').read_bytes()
assert out['archive_byte_identical']
(R/'renders/previews/validation_v6_4.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
