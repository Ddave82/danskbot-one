"""Evaluate the saved shoulder and chest finish against the V6.5 source."""
import bpy,bmesh,json,hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parents[2]
def check(file):
    bpy.ops.wm.open_mainfile(filepath=str(R/file))
    dg=bpy.context.evaluated_depsgraph_get()
    status={}; unchanged={}; trees={}
    for o in bpy.context.scene.objects:
        if o.type not in {'MESH','CURVE'}:continue
        if o.name in ['V66_Cove','Studio_Floor']:continue
        e=o.evaluated_get(dg)
        m=e.to_mesh()
        v=[e.matrix_world@x.co for x in m.vertices]
        f=[tuple(x.vertices) for x in m.polygons]
        if o.name.startswith(('Shoulder_','V66_Bezel','Upper_Arm','Torso_','Chest_')):
            trees[o.name]=BVHTree.FromPolygons(v,f)
        if o.name.startswith(('Shoulder_','V66_Bezel')):
            b=bmesh.new();b.from_mesh(m)
            status[o.name]=[sum(not x.is_manifold for x in b.edges),sum(not x.is_contiguous for x in b.edges)]
            b.free()
        else:
            unchanged[o.name]=hashlib.sha256(repr(([tuple(x) for x in v],f)).encode()).hexdigest()
        e.to_mesh_clear()
    assert bpy.data.objects['Head_Crown'].active_material.name=='V6_4_Soft_Graphite_Pearl'
    pairs={a+' / '+b:len(t.overlap(trees[b])) for a,t in trees.items() for b in trees if a.startswith(('Shoulder_','V66_Bezel')) and a!=b and t.overlap(trees[b])}
    return unchanged,dict(topology=status,crossings=pairs)
before,old=check('blender/models/danskbot_master_v6_5.blend')
after,new=check('blender/models/danskbot_master_v6_6.blend')
scene,photo=check('blender/scenes/danskbot_studio_v6_6.blend')
assert before==after==scene and new==photo
report=dict(unchanged_geometry=len(before),previous=old,current=new)
(R/'renders/previews/validation_v6_6.json').write_text(json.dumps(report,indent=2))
print('GEOMETRY',len(before),new)
