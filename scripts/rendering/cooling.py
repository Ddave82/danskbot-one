"""Render the moving service module as a cropped layer, in register with the board still."""
from pathlib import Path
import math
import sys
import hashlib
import json
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT/'blender/scenes/danskbot_inside_v6_7_1.blend'
SIGNATURE = 'bef119ce263edf4ba251df426381e8d99f6d223c02c203065b1f27d49477fb1e'
DEST = ROOT/'blender/animations/danskbot_cooling.blend'
DRAFT = '--draft' in sys.argv
STEPS = 28

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def ease(x):
    x = max(0,min(1,x))
    return x*x*(3-2*x)

assert sha(BASE)==SIGNATURE
bpy.ops.wm.open_mainfile(filepath=str(BASE))
s=bpy.context.scene
s.frame_set(3)
carrier=bpy.data.objects['Inside | cooling assembly']
end=carrier.location.copy()
assert (end-Vector((-.186,-.177,-.01))).length<.00001
# Freeze the open cutaway. Only move the cooling assembly in this scene.
for ob in s.objects:
    if ob.animation_data and ob.animation_data.action:
        state=ob.hide_render
        ob.animation_data_clear()
        ob.hide_render=state
s.frame_start,s.frame_end=1,STEPS+1
s.render.fps=24
s.timeline_markers.clear()
s.timeline_markers.new('Service cutaway',frame=1)
s.timeline_markers.new('Clear front',frame=11)
s.timeline_markers.new('Board',frame=STEPS+1)
guides=[ob for ob in s.objects if ob.name.startswith('Alignment guide')]
assert len(guides)==48
for i in range(STEPS+1):
    t=i/STEPS
    # Draw forward first, then sideways. Guides appear behind the departing part.
    carrier.location=Vector((end.x*ease((t-.18)/.82),end.y*ease(t/.84),end.z*ease(t)))
    carrier.keyframe_insert(data_path='location',frame=i+1)
    for n,ob in enumerate(guides):
        ob.hide_render=(n%24+.5)/24>ease((t-.38)/.62)
        ob.keyframe_insert(data_path='hide_render',frame=i+1)
s.frame_set(1)
s['Notes']='Illustrative disassembly with an open, partially sectioned shell. Clear the render border for a full camera frame.'
r=s.render
r.resolution_x,r.resolution_y=1200,1440
r.resolution_percentage=100
r.use_border=r.use_crop_to_border=True
r.border_min_x,r.border_max_x=0,.6875
r.border_min_y,r.border_max_y=.25,.5625
r.filepath='//../../renders/final/cooling/slide-'
r.image_settings.file_format='WEBP'
r.image_settings.quality=96
r.image_settings.color_mode='RGB'
s.cycles.samples=18
s.cycles.adaptive_min_samples=6
s.cycles.adaptive_threshold=.02
s.cycles.use_animated_seed=False
r.use_persistent_data=True
if DRAFT:
    s.cycles.samples=6
    r.image_settings.file_format='PNG'
    r.image_settings.color_depth='8'
else:
    bpy.ops.wm.save_as_mainfile(filepath=str(DEST))
folder=ROOT/('renders/previews/cooling' if DRAFT else 'renders/final/cooling')
folder.mkdir(exist_ok=True,parents=True)
for i in ([0,14,28] if DRAFT else range(STEPS+1)):
    s.frame_set(i+1)
    bpy.context.view_layer.update()
    assert not bpy.data.objects['Chest_Service_Hatch'].hide_render
    assert bpy.data.objects['Scan | Chest_Service_Hatch'].hide_render
    file=folder/(f'slide-{i:02d}'+('.png' if DRAFT else '.webp'))
    r.filepath=str(file)
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    file.with_suffix('.json').write_text(json.dumps(dict(frame=i+1,source=SIGNATURE,sha256=sha(file),
        matrix=[list(row) for row in s.camera.matrix_world],lens=s.camera.data.lens,
        offset=list(carrier.location),samples=s.cycles.samples),indent=2))
assert sha(BASE)==SIGNATURE
