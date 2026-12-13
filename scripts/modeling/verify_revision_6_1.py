"""Verify actual V6.1 artifact, preservation, topology and matched render setup."""
import bpy,bmesh,hashlib,json,math,struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
manifest=json.loads((ROOT/'docs/revision_6_1_input_hashes.json').read_text())
for path,h in manifest.items():
    assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h,path

def preserved():
    names=set()
    for group in ['Head','Visor','Head_Elements','Hands','Feet']:
        names.update(o.name for o in bpy.data.collections[group].objects if o.type=='MESH')
    names.update(['Torso_Front_Lower','Torso_Back_Shell','Chest_Service_Hatch','Dannebrog','Service_Hatch_Recess'])
    for suffix in ['L','R']:
        names.update(part+suffix for part in ['Upper_Arm_','Forearm_','Thigh_','Shin_','Patella_'])
    dg=bpy.context.evaluated_depsgraph_get();out={}
    for name in sorted(names):
        ob=bpy.data.objects[name];ev=ob.evaluated_get(dg);me=ev.to_mesh()
        payload={'vertices':[tuple(round(c,7) for c in ev.matrix_world@v.co) for v in me.vertices],
                 'faces':[tuple(p.vertices) for p in me.polygons],
                 'materials':[m.name if m else None for m in ob.data.materials]}
        out[name]=hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()
        ev.to_mesh_clear()
    return out

bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blender/models/danskbot_master_v6_archive.blend'))
before=preserved()
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blender/models/danskbot_master_v6_1.blend'))
after=preserved();assert before==after,{'changed_protected_objects':[n for n in before if before[n]!=after[n]]}
s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();results={}
new_names=json.loads(s['V6_1_components'])
for name in new_names+['Waist_Flexure','Pelvis_Frame','Hip_L','Hip_R']:
    ob=bpy.data.objects[name];ev=ob.evaluated_get(dg);me=ev.to_mesh();bm=bmesh.new();bm.from_mesh(me)
    assert all(e.is_manifold for e in bm.edges),('open/nonmanifold',name)
    assert all(e.is_contiguous for e in bm.edges),('winding',name)
    assert all(math.isfinite(c) for v in me.vertices for c in v.co),name
    volume=bm.calc_volume(signed=True);assert volume>0,('inverted shell',name,volume)
    results[name]={'evaluated_vertices':len(me.vertices),'closed':True,'consistent_winding':True,'positive_volume':True}
    bm.free();ev.to_mesh_clear()
for suffix in ['L','R']:
    for component,joint in [('Shoulder_Cap','Shoulder'),('Shoulder_Underlay','Shoulder'),('Shoulder_Joint','Shoulder'),('Elbow_Core','Elbow'),('Elbow_Axle','Elbow'),('Knee_Core','Knee'),('Knee_Axle','Knee'),('Hip','Hip')]:
        assert bpy.data.objects[component+'_'+suffix].parent.name=='V6_'+joint+'_Pivot_'+suffix
for ob in s.objects:
    seen=set();parent=ob
    while parent:
        assert parent.name not in seen,('parent cycle',ob.name)
        seen.add(parent.name);parent=parent.parent
images={}
views=['front','side','back','hero_34','shoulder_detail','waist_pelvis']
for prefix in ['danskbot_v6_1_','danskbot_v6_matched_6_1_']:
    for view in views:
        p=ROOT/'renders/previews'/f'{prefix}{view}.png';raw=p.read_bytes();assert raw[:8]==b'\x89PNG\r\n\x1a\n'
        w,h,depth=struct.unpack('>IIB',raw[16:25]);assert h==1500 and depth==16
        assert w==(1125 if view in views[:4] else 1500)
        images[p.name]={'width':w,'height':h,'bit_depth':depth}
a=json.loads((ROOT/'renders/previews/danskbot_v6_1_setup.json').read_text())
b=json.loads((ROOT/'renders/previews/danskbot_v6_matched_6_1_setup.json').read_text())
assert a==b,'Comparison camera/light/color setup differs'
intersections=json.loads((ROOT/'renders/previews/intersections_v6_1.json').read_text())
assert intersections['model_sha256']==hashlib.sha256((ROOT/'blender/models/danskbot_master_v6_1.blend').read_bytes()).hexdigest()
assert all(count==0 for count in intersections['pairs'].values())
result={'blender':bpy.app.version_string,'protected_input_file_count':len(manifest),'protected_input_hashes_unchanged':True,
 'preserved_evaluated_geometry_and_material_slots':before,'evaluated_components':results,'new_component_names':new_names,'matched_render_setup':True,
 'targeted_pelvis_intersections':intersections,
 'joint_parenting_checked':True,'hierarchy_cycles':False,'images':images,
 'visual_release':False,'scope':'Checks establish preservation and mesh topology, not reference fidelity, engineering function or collision-free articulation.'}
(ROOT/'renders/previews/validation_v6_1.json').write_text(json.dumps(result,indent=2)+'\n')
print('V6_1_VALIDATED',len(results),'components;',len(before),'preserved objects;',len(images),'renderings')
