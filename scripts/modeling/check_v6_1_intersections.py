"""Targeted static collision check for the V6.1 pelvis; not an articulation test."""
import bpy,json,hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2]
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blender/models/danskbot_master_v6_1.blend'))
dg=bpy.context.evaluated_depsgraph_get()
def tree(name):
 ob=bpy.data.objects[name];ev=ob.evaluated_get(dg);me=ev.to_mesh()
 result=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons],epsilon=.000001)
 ev.to_mesh_clear();return result
panels=['Pelvis_Front_Panel','Pelvis_Back_Panel','Pelvis_Side_L','Pelvis_Side_R']
backing=['Waist_Flexure','Pelvis_Frame','Hip_L','Hip_R']
trees={n:tree(n) for n in panels+backing}
results={f'{a} / {b}':len(trees[a].overlap(trees[b])) for a in panels for b in backing}
(ROOT/'renders/previews/intersections_v6_1.json').write_text(json.dumps({'model_sha256':hashlib.sha256((ROOT/'blender/models/danskbot_master_v6_1.blend').read_bytes()).hexdigest(),'scope':'Static triangle-surface intersections: four pelvis panels against waist, frame and hip exteriors; no motion or whole-body clearance guarantee','pairs':results},indent=2)+'\n')
print('PELVIS_INTERSECTIONS',json.dumps(results))
assert all(count==0 for count in results.values()),'Pelvis surface intersections remain'
