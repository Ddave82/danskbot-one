import bpy,bmesh,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[2];changed=['Head_Crown','Black_Visor','Head_Ceramic_Shell','Sensor_Brow_Inlay']
def signature():
 dg=bpy.context.evaluated_depsgraph_get();out={}
 for o in bpy.context.scene.objects:
  if o.type!='MESH' or o.name in changed:continue
  e=o.evaluated_get(dg);m=e.to_mesh();out[o.name]=hashlib.sha256(repr(([tuple(e.matrix_world@v.co) for v in m.vertices],[tuple(f.vertices) for f in m.polygons],[x.name for x in m.materials])).encode()).hexdigest();e.to_mesh_clear()
 return out
def studio():
 s=bpy.context.scene
 return repr(([(o.name,tuple(tuple(r) for r in o.matrix_world),o.data.energy,tuple(o.data.color),getattr(o.data,'size',None)) for o in s.objects if o.type=='LIGHT'],s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure))
bpy.ops.wm.open_mainfile(filepath=str(R/'blender/models/danskbot_master_v6_2.blend'));old=signature();oldstudio=studio()
bpy.ops.wm.open_mainfile(filepath=str(R/'blender/models/danskbot_master_v6_3.blend'));new=signature();assert old==new;assert oldstudio==studio()
out={'preserved_meshes':len(old),'unchanged_body':True,'unchanged_lights_color':True,'components':{},'visual_release':False}
for n in changed:
 o=bpy.data.objects[n];e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();bm=bmesh.new();bm.from_mesh(m);out['components'][n]={'boundary_edges':sum(x.is_boundary for x in bm.edges),'nonmanifold_edges':sum(not x.is_manifold for x in bm.edges),'consistent_winding':all(x.is_contiguous for x in bm.edges),'signed_volume':bm.calc_volume(signed=True)};bm.free();e.to_mesh_clear()
from mathutils.bvhtree import BVHTree
from mathutils import Vector
dg=bpy.context.evaluated_depsgraph_get();meshdata={}
for name in changed:
 o=bpy.data.objects[name];e=o.evaluated_get(dg);m=e.to_mesh();meshdata[name]=([e.matrix_world@v.co for v in m.vertices],[tuple(f.vertices) for f in m.polygons]);e.to_mesh_clear()
trees={n:BVHTree.FromPolygons(*data) for n,data in meshdata.items()}
out['surface_intersections']={a+' / '+b:len(trees[a].overlap(trees[b])) for i,a in enumerate(changed) for b in changed[i+1:]}
out['sampled_lift_intersections']={}
for dz in [.005,.02,.08]:
 vs,fs=meshdata['Head_Crown'];tree=BVHTree.FromPolygons([v+Vector((0,0,dz)) for v in vs],fs)
 out['sampled_lift_intersections'][str(dz)]={n:len(tree.overlap(trees[n])) for n in changed if n!='Head_Crown'}
ear_names=[o.name for o in bpy.data.collections['Head_Elements'].objects if o.type=='MESH' and ('Ear' in o.name or 'Side' in o.name)]
out['cap_ear_intersections']={}
for name in ear_names:
 o=bpy.data.objects[name];e=o.evaluated_get(dg);m=e.to_mesh();tree=BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],[tuple(f.vertices) for f in m.polygons]);e.to_mesh_clear()
 out['cap_ear_intersections'][name]=len(trees['Head_Crown'].overlap(tree))
for c in out['components'].values():assert c['boundary_edges']==0 and c['nonmanifold_edges']==0 and c['consistent_winding'] and c['signed_volume']>0
assert not any(out['surface_intersections'].values())
out['model_sha256']=hashlib.sha256((R/'blender/models/danskbot_master_v6_3.blend').read_bytes()).hexdigest();(R/'renders/previews/validation_v6_3.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
