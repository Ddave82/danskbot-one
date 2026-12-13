"""Öffnet M1, neue Masterdatei und Winkpose ohne sie zu verändern."""
import bpy
import hashlib
import json
from pathlib import Path

root=Path(__file__).resolve().parents[2]
body_collections=['Torso','Chest','Arms','Hands','Legs','Feet','Joints']
def body_fingerprint():
    result={}
    for group in body_collections:
        for obj in bpy.data.collections[group].objects:
            if obj.type!='MESH':continue
            coordinates=[tuple(round(v,7) for v in (obj.matrix_world @ vertex.co)) for vertex in obj.data.vertices]
            result[obj.name]=hashlib.sha256(repr(coordinates).encode()).hexdigest()
    return result
bpy.ops.wm.open_mainfile(filepath=str(root/'blender/models/danskbot_master_m1.blend'))
original=body_fingerprint()
bpy.ops.wm.open_mainfile(filepath=str(root/'blender/models/danskbot_master.blend'))
current=body_fingerprint()
assert original==current,'Neutrale Körpergeometrie weicht von M1 ab'
assert 'Black_Visor' in bpy.data.objects
assert all(name in bpy.data.cameras for name in ['front','hero_34','head_front','head_34','head_side','head_back','wave'])
assert bpy.context.scene.cycles.samples==40
shell=bpy.data.objects['Head_Ceramic_Shell']
points=[shell.matrix_world @ v.co for v in shell.data.vertices]
chin_low=min(v.z for v in points if v.y<-.08)
rear_low=min(v.z for v in points if v.y>.04)
assert rear_low-chin_low>.03,'Hintere Kieferlinie steigt nicht ausreichend an'
lower_width=max(abs(v.x) for v in points if v.z<1.535)
cheek_width=max(abs(v.x) for v in points if 1.60<v.z<1.66)
assert lower_width<.8*cheek_width,'Kinn läuft nicht schmaler zu'
neutral=bpy.data.objects['Forearm_R'].matrix_world.copy()
ring_relative=bpy.data.objects['Ear_Center'].matrix_world.inverted() @ bpy.data.objects['Ear_Light_Ring'].matrix_world
object_count=len(bpy.context.scene.objects)
bpy.ops.wm.open_mainfile(filepath=str(root/'blender/scenes/danskbot_wave.blend'))
assert bpy.data.objects['Forearm_R'].matrix_world!=neutral,'Winkpose nicht gespeichert'
assert bpy.context.scene.camera.name=='Camera_wave'
posed_relative=bpy.data.objects['Ear_Center'].matrix_world.inverted() @ bpy.data.objects['Ear_Light_Ring'].matrix_world
assert max(abs(ring_relative[r][c]-posed_relative[r][c]) for r in range(4) for c in range(4))<1e-5,'Kopfring folgt nicht der Pose'
result={'blender':bpy.app.version_string,'neutral_body_unchanged':True,'body_meshes_checked':len(current),'master_objects':object_count,'wave_pose_saved':True,'head_ring_follows_pose':True,'required_cameras_present':True,'chin_low_z':round(chin_low,4),'rear_underside_z':round(rear_low,4),'lower_jaw_half_width':round(lower_width,4),'cheek_half_width':round(cheek_width,4)}
(root/'renders/previews/validation_v3.json').write_text(json.dumps(result,indent=2)+'\n')
print('VALIDATED',result)
