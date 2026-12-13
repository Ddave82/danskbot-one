"""One turns towards the lens and greets the viewer. Blender 4.5 / Cycles."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
import bpy

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT/'blender/scenes/danskbot_campaign_launch.blend'
SIGNATURE = '8e016607f3a2076ed7454ee51df77804dbdf6e5539eba31621f3c20067f6cde7'
DEST = ROOT/'blender/animations/danskbot_greeting.blend'
COUNT = 49

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def pose(s, yaw, tilt):
    # A gentle anticipatory lift, turn with a small overshoot and a delayed nod.
    s.frame_start, s.frame_end = 1, COUNT
    s.render.fps = 24
    for frame, tag in [(1,'Portrait'),(27,'Meet gaze'),(38,'Nod'),(49,'Settle')]:
        s.timeline_markers.new(tag,frame=frame)
    for obj, axis, keys in [
        (yaw,2,[(1,0),(4,-.9),(27,33),(34,31.7),(49,31.9)]),
        (tilt,0,[(1,0),(8,-1.7),(24,1.8),(29,1.1),(38,7.2),(47,1.8),(49,1.9)])
    ]:
        rest = obj.rotation_euler[axis]
        for frame,value in keys:
            obj.rotation_euler[axis] = rest + math.radians(value)
            obj.keyframe_insert(data_path='rotation_euler', index=axis, frame=frame)
        for curve in obj.animation_data.action.fcurves:
            for point in curve.keyframe_points:
                point.interpolation = 'BEZIER'
                point.handle_left_type = point.handle_right_type = 'AUTO_CLAMPED'
    s.frame_set(1)
    s['Notes']='One greeting / visual motion study. Fixed camera, yaw and pitch only.'
    s.render.filepath='//../../renders/final/greeting/hello-'
    s.render.resolution_x=s.render.resolution_y=1200
    s.render.resolution_percentage=100
    s.render.film_transparent=True
    s.render.image_settings.file_format='WEBP'
    s.render.image_settings.color_mode='RGBA'
    s.render.image_settings.quality=96
    s.render.use_persistent_data=True
    s.cycles.samples=16
    s.cycles.adaptive_min_samples=5
    s.cycles.adaptive_threshold=.022
    s.cycles.use_denoising=True
    s.cycles.use_animated_seed=False

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--draft',action='store_true')
    parser.add_argument('--resume',action='store_true')
    parser.add_argument('--saved',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert sha(SOURCE)==SIGNATURE
    bpy.ops.wm.open_mainfile(filepath=str(DEST if args.saved else SOURCE))
    s=bpy.context.scene
    yaw,tilt=[bpy.data.objects['V6_4_Head_'+name+'_Anchor'] for name in ['Yaw','Tilt']]
    assert tilt.parent==yaw
    if not args.saved:
        pose(s,yaw,tilt)
        if not args.draft:
            bpy.ops.wm.save_as_mainfile(filepath=str(DEST))
    folder=ROOT/('renders/previews/greeting' if args.draft else 'renders/final/greeting')
    folder.mkdir(exist_ok=True,parents=True)
    records=[]
    if args.draft:
        s.render.resolution_percentage=35
        s.render.image_settings.file_format='PNG'
        s.render.image_settings.color_depth='8'
        s.cycles.samples=5
        s.cycles.adaptive_min_samples=3
    camera=s.camera.matrix_world.copy()
    hatch=bpy.data.objects['Chest_Service_Hatch'].matrix_world.copy()
    for frame in ([1,16,27,38,49] if args.draft else range(1,COUNT+1)):
        s.frame_set(frame)
        bpy.context.view_layer.update()
        assert s.camera.matrix_world==camera
        assert bpy.data.objects['Chest_Service_Hatch'].matrix_world==hatch
        file=folder/(f'hello-{frame:02d}'+('.png' if args.draft else '.webp'))
        meta=file.with_suffix('.json')
        info=dict(frame=frame,yaw=math.degrees(yaw.rotation_euler.z),pitch=math.degrees(tilt.rotation_euler.x),
                  source=SIGNATURE,samples=s.cycles.samples)
        if args.resume and meta.exists() and file.exists():
            if json.loads(meta.read_text())==dict(info,sha256=sha(file)):
                continue
        s.render.filepath=str(file)
        assert 'FINISHED' in bpy.ops.render.render(write_still=True)
        meta.write_text(json.dumps(dict(info,sha256=sha(file)),indent=2))
    assert sha(SOURCE)==SIGNATURE

if __name__=='__main__':
    main()
