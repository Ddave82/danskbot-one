"""A seated-joint waving study with fixed feet and a fixed studio camera."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT/'blender/scenes/danskbot_studio_v6_7_1.blend'
SIGNATURE = '2ee3e8f847f61bf4f94bd888b3d548c9249d78459e4d56866b3dcbfddd65150d'
DEST = ROOT/'blender/animations/danskbot_wave_v1.blend'
COUNT = 61

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def build():
    bpy.ops.wm.open_mainfile(filepath=str(BASE))
    s = bpy.context.scene
    ob = bpy.data.objects
    # The static study left the elbow caps on the root. Carry them with the
    # forearm so no joint surface stays behind when the shoulder rotates.
    for side in ('R','L'):
        for prefix in ('Elbow_Core_','Elbow_Axle_'):
            part=ob.get(prefix+side)
            if part:
                matrix=part.matrix_world.copy()
                part.parent=ob['V6_Elbow_Pivot_'+side]
                part.matrix_world=matrix
    c = s.camera
    c.location = (1.0,-3.5,1.31)
    c.rotation_euler = (Vector((.025,0,.88))-c.location).to_track_quat('-Z','Y').to_euler()
    c.data.type = 'ORTHO'
    c.data.ortho_scale = 1.99
    c.data.dof.use_dof = False
    s.timeline_markers.clear()
    for frame,tag in [(1,'Rest'),(24,'Raise'),(40,'Wave'),(61,'Rest')]:
        s.timeline_markers.new(tag,frame=frame)
    # Formed shells, liners and joint surfaces follow the existing pivots.
    keys = [
        ('V6_Shoulder_Pivot_R',0,[(1,0),(8,-2),(24,-5),(43,-5),(61,0)]),
        ('V6_Shoulder_Pivot_R',1,[(1,0),(24,-42),(43,-42),(61,0)]),
        ('V6_Elbow_Pivot_R',0,[(1,0),(25,8),(43,8),(61,0)]),
        ('V6_Elbow_Pivot_R',1,[(1,0),(8,-6),(25,-132),(43,-132),(61,0)]),
        ('V6_Wrist_Pivot_R',1,[(1,0),(25,0),(31,-12),(37,10),(43,-9),(49,2),(61,0)]),
        ('V6_Wrist_Pivot_R',2,[(1,0),(25,-22),(43,-22),(61,0)]),
        ('V6_4_Head_Yaw_Anchor',2,[(1,0),(24,15),(43,15),(61,0)]),
        ('V6_4_Head_Tilt_Anchor',0,[(1,0),(28,-2),(42,2),(61,0)]),
    ]
    for name,axis,poses in keys:
        target=ob[name]
        rest=target.rotation_euler[axis]
        for frame,value in poses:
            target.rotation_euler[axis]=rest+math.radians(value)
            target.keyframe_insert('rotation_euler',index=axis,frame=frame)
        for curve in target.animation_data.action.fcurves:
            for key in curve.keyframe_points:
                key.handle_left_type=key.handle_right_type='AUTO_CLAMPED'
    s.frame_start,s.frame_end=1,COUNT
    s.render.fps=24
    s['Notes']='Illustrative wave. Existing transform pivots, planted feet. No gait or mechanical validation.'
    s.render.engine='CYCLES'
    s.cycles.device='CPU'
    s.cycles.samples=20
    s.cycles.adaptive_min_samples=6
    s.cycles.adaptive_threshold=.022
    s.cycles.use_denoising=True
    s.cycles.use_animated_seed=False
    s.render.use_persistent_data=True
    s.render.resolution_x,s.render.resolution_y=960,1200
    s.render.resolution_percentage=100
    s.render.film_transparent=False
    s.render.image_settings.file_format='WEBP'
    s.render.image_settings.quality=96
    s.render.image_settings.color_mode='RGB'
    s.render.filepath='//../../renders/final/gesture/wave-'
    s.frame_set(1)
    return s

def main():
    p=argparse.ArgumentParser()
    for arg in ('draft','saved','resume'):
        p.add_argument('--'+arg,action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert sha(BASE)==SIGNATURE
    if args.saved:
        bpy.ops.wm.open_mainfile(filepath=str(DEST))
        s=bpy.context.scene
    else:
        s=build()
    if not args.draft and not args.saved:
        bpy.ops.wm.save_as_mainfile(filepath=str(DEST))
    folder=ROOT/('renders/previews/gesture' if args.draft else 'renders/final/gesture')
    folder.mkdir(exist_ok=True,parents=True)
    if args.draft:
        s.render.resolution_percentage=42
        s.cycles.samples=6
        s.cycles.adaptive_min_samples=3
        s.render.image_settings.file_format='PNG'
        s.render.image_settings.color_depth='8'
    fixed={name:bpy.data.objects[name].matrix_world.copy() for name in ['Foot_Sole_R','Foot_Sole_L','Chest_Service_Hatch']}
    for frame in ([1,24,37,49,61] if args.draft else range(1,COUNT+1)):
        s.frame_set(frame)
        bpy.context.view_layer.update()
        assert all(bpy.data.objects[name].matrix_world==matrix for name,matrix in fixed.items())
        file=folder/(f'wave-{frame:02d}'+('.png' if args.draft else '.webp'))
        info=file.with_suffix('.json')
        if args.resume and info.exists() and file.exists() and json.loads(info.read_text())['sha256']==sha(file):
            continue
        s.render.filepath=str(file)
        assert 'FINISHED' in bpy.ops.render.render(write_still=True)
        info.write_text(json.dumps(dict(frame=frame,source=SIGNATURE,sha256=sha(file),samples=s.cycles.samples,
            matrix=[list(row) for row in s.camera.matrix_world],shoulder=list(bpy.data.objects['V6_Shoulder_Pivot_R'].rotation_euler),
            wrist=list(bpy.data.objects['V6_Wrist_Pivot_R'].rotation_euler)),indent=2))
    assert sha(BASE)==SIGNATURE

if __name__=='__main__':
    main()
