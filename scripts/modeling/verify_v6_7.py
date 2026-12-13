"""Check the two saved V6.7 documents in a fresh Blender process."""
import bpy, bmesh, json, hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree

R = Path(__file__).resolve().parents[2]
def signature(o):
    h = hashlib.sha256()
    h.update(repr([list(row) for row in o.matrix_world]).encode())
    h.update(repr([tuple(v.co) for v in o.data.vertices]).encode())
    h.update(repr([tuple(p.vertices) for p in o.data.polygons]).encode())
    return h.hexdigest()

def inspect(path, full):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    obs = bpy.context.scene.objects
    assert obs['Head_Crown'].active_material.name == 'V6_4_Soft_Graphite_Pearl'
    assert obs['Head_Crown'].parent.name == 'Head_Cover_Lift_Anchor'
    assert obs['Dannebrog'].parent == obs['Chest_Service_Hatch']
    meshes = {o.name:signature(o) for o in obs if o.type=='MESH' and o.name!='V66_Cove'}
    report = dict(file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),mesh_count=len(meshes))
    if full:
        check = ['Head_Crown','Head_Ceramic_Shell','Black_Visor','Sensor_Brow_Inlay']
        check += [p+q for p in ('Patella_','Knee_Core_','Shin_','Thigh_','Upper_Arm_','Shoulder_Joint_') for q in 'RL']
        result={}
        dg=bpy.context.evaluated_depsgraph_get()
        for name in check:
            ev=obs[name].evaluated_get(dg)
            me=ev.to_mesh()
            bm=bmesh.new()
            bm.from_mesh(me)
            bad=sum(not e.is_contiguous or not e.is_manifold for e in bm.edges)
            vol=bm.calc_volume(signed=True)
            bm.free()
            # Ignore pairs sharing a boundary vertex when checking folded surfaces.
            f=[tuple(face.vertices) for face in me.polygons]
            tree=BVHTree.FromPolygons([v.co for v in me.vertices],f)
            overlap=sum(1 for i,j in tree.overlap(tree) if i<j and set(f[i]).isdisjoint(f[j]))
            result[name]=[bad,round(vol,10),overlap]
            ev.to_mesh_clear()
        report['edge_errors_volume_self_crossings']=result
        print('LOWER',len(obs['Torso_Front_Lower'].data.vertices),flush=True)
    return meshes,report

before,_=inspect(R/'blender/models/danskbot_master_v6_6.blend',False)
a,master=inspect(R/'blender/models/danskbot_master_v6_7_1.blend',True)
b,studio=inspect(R/'blender/scenes/danskbot_studio_v6_7_1.blend',False)
assert a==b
neck=[k for k in before if k.startswith(('V6_4_','V6_5_'))]
assert all(a[k]==before[k] for k in neck+['Chest_Service_Hatch','Dannebrog'])
out=dict(master=master,studio=studio,matching_control_meshes=len(a),protected_neck=neck)
(R/'renders/previews/validation_v6_7_1.json').write_text(json.dumps(out,indent=2))
print('SAVED AND VERIFIED',out,flush=True)

