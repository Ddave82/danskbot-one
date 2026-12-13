"""Archive, head preservation, evaluated shell integrity and output checks."""
import bpy,bmesh,hashlib,json,math,struct
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
for path,digest in json.loads((ROOT/'docs/revision_6_input_hashes.json').read_text()).items():
    assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
def head():
    data={}
    for name in ['Head','Visor','Head_Elements']:
        for ob in bpy.data.collections[name].objects:
            if ob.type=='MESH':
                data[ob.name]=[(tuple(round(x,7) for x in ob.matrix_world@v.co)) for v in ob.data.vertices]
    return hashlib.sha256(repr(sorted(data.items())).encode()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blender/models/danskbot_master_v5_archive.blend'))
before=head()
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blender/models/danskbot_master_v6.blend'))
assert head()==before,'Head geometry changed'
s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
names=json.loads(s['V6_components']);mesh_results={}
for name in names:
    ob=bpy.data.objects[name];ev=ob.evaluated_get(dg);me=ev.to_mesh()
    bm=bmesh.new();bm.from_mesh(me)
    assert all(e.is_manifold for e in bm.edges),('non-manifold',name)
    assert all(e.is_contiguous for e in bm.edges),('inconsistent face winding',name)
    volume=bm.calc_volume(signed=True);assert volume>0,('inverted',name)
    assert all(math.isfinite(c) for v in me.vertices for c in v.co),name
    mesh_results[name]={'vertices':len(me.vertices),'closed':True,'consistent_face_winding':True,'positive_volume':True}
    bm.free();ev.to_mesh_clear()
seams={}
for suffix in ['L','R']:
    for prefix in ['V6_Shoulder_Seam_','V6_Hip_Panel_Seam_']:
        ob=bpy.data.objects[prefix+suffix];assert ob.parent
        target=ob.parent.evaluated_get(dg);inv=target.matrix_world.inverted();distances=[]
        for spline in ob.data.splines:
            for point in spline.points:
                local=inv@(ob.matrix_world@Vector(point.co[:3]))
                hit,co,normal,_=target.closest_point_on_mesh(local)
                assert hit,ob.name
                distances.append((co-local).length)
        assert max(distances)<.0001,('floating trim line',ob.name,max(distances))
        seams[ob.name]=max(distances)
for suffix in ['L','R']:
    for i in range(1,5):
        assert any(o.name.startswith(suffix+'_Finger'+str(i)+'_Segment') for o in s.objects)
    assert any(o.name.startswith(suffix+'_Thumb_Segment') for o in s.objects)
    for joint in ['Shoulder','Elbow','Wrist','Hip','Knee','Ankle']:
        assert bpy.data.objects.get('V6_'+joint+'_Pivot_'+suffix)
    assert bpy.data.objects['Palm_'+suffix].parent.name=='V6_Wrist_Pivot_'+suffix
for ob in s.objects:
    seen=set();parent=ob
    while parent:
        assert parent.name not in seen,('parent cycle',ob.name)
        seen.add(parent.name);parent=parent.parent
lid=bpy.data.objects['Chest_Service_Hatch']
assert bpy.data.objects['Dannebrog'].parent==lid
assert any(m.type=='SOLIDIFY' and abs(m.thickness-.002)<1e-6 for m in lid.modifiers)
images={}
for prefix,views in [('danskbot_v6_',['front','side','back','hero_34','upper_body','arms_hands','hips_legs']),('danskbot_v5_matched_',['front','side','back','hero_34']),('danskbot_v6_silhouette_',['front'])]:
    for view in views:
        path=ROOT/'renders/previews'/f'{prefix}{view}.png';data=path.read_bytes()
        assert data[:8]==b'\x89PNG\r\n\x1a\n'
        w,h,depth=struct.unpack('>IIB',data[16:25]);assert h==1500 and depth==16
        images[path.name]=[w,h,depth]
silhouette=bpy.data.images.load(str(ROOT/'renders/previews/danskbot_v6_silhouette_front.png'),check_existing=False)
assert silhouette.channels==4
assert silhouette.pixels[3]<.001,'Silhouette corner must be transparent'
center=((silhouette.size[1]//2)*silhouette.size[0]+silhouette.size[0]//2)*4
assert silhouette.pixels[center+3]>.99,'Silhouette body must be opaque'
bpy.data.images.remove(silhouette)
setup=json.loads((ROOT/'renders/previews/v6_setup.json').read_text())
baseline=json.loads((ROOT/'renders/previews/v6_matched_v5_setup.json').read_text())
assert setup==baseline,'Comparison cameras/lights differ'
result={'blender':bpy.app.version_string,'archives_and_old_renders_unchanged':True,'head_geometry_unchanged':True,
 'head_sha256':before,'evaluated_shells':mesh_results,'trim_line_max_distance_m':seams,'five_digits_each_hand':True,'hierarchy_cycles':False,
 'matched_camera_and_light_settings':True,'silhouette_transparency_checked':True,'images':images,'visual_fidelity_approval':False,
 'limitation':'Topology tests do not establish exact reference fidelity or collision-free articulated motion.'}
(ROOT/'renders/previews/validation_v6.json').write_text(json.dumps(result,indent=2)+'\n')
print('V6_VALIDATED',len(names),'shells',len(images),'images')
