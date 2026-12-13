"""Scope, closed geometry, self-crossings and static seam clearance for V6.5."""
import bpy,bmesh,json,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parents[2];changed=['Head_Crown','Head_Ceramic_Shell']
def meshdata(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh()
 v=[e.matrix_world@x.co for x in m.vertices];f=[tuple(x.vertices) for x in m.polygons];e.to_mesh_clear();return v,f

def scope():
 d={}
 for o in bpy.context.scene.objects:
  if o.type not in ['MESH','CURVE'] or o.name in changed or o.name.startswith('V6_5_'):continue
  v,f=meshdata(o);d[o.name]=hashlib.sha256(repr(([tuple(x) for x in v],f,[m.name for m in o.data.materials],o.parent.name if o.parent else None)).encode()).hexdigest()
 return d

def studio():
 s=bpy.context.scene
 return repr(([(o.name,tuple(tuple(r) for r in o.matrix_world),o.data.energy,tuple(o.data.color),getattr(o.data,'size',None)) for o in s.objects if o.type=='LIGHT'],s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure))

def outer_data(o):
 N=len(o.data.vertices)//2
 return [o.matrix_world@v.co for v in o.data.vertices[:N]],[tuple(f.vertices) for f in o.data.polygons if all(i<N for i in f.vertices)]
def self_hits(v,f):
 tree=BVHTree.FromPolygons(v,f)
 return [(a,b) for a,b in tree.overlap(tree) if a<b and not set(f[a]).intersection(f[b])]
bpy.ops.wm.open_mainfile(filepath=str(R/'blender/models/danskbot_master_v6_4_archive.blend'));before=scope();lighting=studio();old={n:outer_data(bpy.data.objects[n]) for n in changed}
bpy.ops.wm.open_mainfile(filepath=str(R/'blender/models/danskbot_master_v6_5.blend'));assert before==scope(),'Protected geometry or hierarchy changed';assert lighting==studio()
assert bpy.data.objects['Head_Crown'].data.materials[0].name=='V6_4_Soft_Graphite_Pearl'
assert bpy.data.objects['Head_Crown'].parent.name=='Head_Cover_Lift_Anchor'
report={'protected_objects':len(before),'approved_neck_preserved':True,'unchanged_studio':True,'selected_material':'B','finish_visual_release':False,'components':{},'outer_surface_checks':{},'static_intersections':{}}
dg=bpy.context.evaluated_depsgraph_get();trees={};names=changed+[o.name for o in bpy.context.scene.objects if o.name.startswith('V6_5_') and o.type=='MESH']
for o in bpy.context.scene.objects:
 if o.type!='MESH':continue
 v,f=meshdata(o);trees[o.name]=BVHTree.FromPolygons(v,f)
 if o.name in names:
  e=o.evaluated_get(dg);m=e.to_mesh();bm=bmesh.new();bm.from_mesh(m)
  r={'nonmanifold_edges':sum(not x.is_manifold for x in bm.edges),'consistent_winding':all(x.is_contiguous for x in bm.edges),'signed_volume':bm.calc_volume(signed=True)}
  r['nonadjacent_self_intersections']=len(self_hits(v,f))
  report['components'][o.name]=r;bm.free();e.to_mesh_clear()
  assert r['nonmanifold_edges']==0 and r['consistent_winding'] and r['signed_volume']>0,(o.name,r)
for n in changed:
 v,f=outer_data(bpy.data.objects[n]);ov,of=old[n];tree=BVHTree.FromPolygons(ov,of)
 distances=[tree.find_nearest(pt)[3] for pt in v]
 hits=self_hits(v,f)
 report['outer_surface_checks'][n]={'self_crossings_before':len(self_hits(ov,of)),'self_crossings_after':len(hits),'self_crossing_centres_sample':[list(sum((v[i] for i in f[a]),Vector())/len(f[a])) for a,b in hits[:12]],'nearest_original_max_m':max(distances),'nearest_original_p99_m':float(np.quantile(distances,.99))}
for n in names:
 for other,tree in trees.items():
  if n==other or other.startswith('Studio'):continue
  hits=trees[n].overlap(tree)
  if hits:report['static_intersections'][n+' / '+other]=len(hits)
report['archive_byte_identical']=(R/'blender/models/danskbot_master_v6_4.blend').read_bytes()==(R/'blender/models/danskbot_master_v6_4_archive.blend').read_bytes()
report['model_sha256']=hashlib.sha256((R/'blender/models/danskbot_master_v6_5.blend').read_bytes()).hexdigest()
(R/'renders/previews/validation_v6_5.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2),flush=True)
assert all(r['self_crossings_after']==0 for r in report['outer_surface_checks'].values())
assert not report['static_intersections']
assert all(r['nonadjacent_self_intersections']==0 for r in report['components'].values())
