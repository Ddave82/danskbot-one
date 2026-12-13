"""Three close-ups of the existing product surfaces for the materials chapter."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'blender/scenes/danskbot_studio_v6_7_1.blend'
SIGNATURE='2ee3e8f847f61bf4f94bd888b3d548c9249d78459e4d56866b3dcbfddd65150d'
VIEWS={
 'shell':((.30,-.85,1.49),(0,-.075,1.345),98),
 'light':((.73,-.34,1.70),(.055,-.005,1.615),142),
 'hand':((.60,-.87,.98),(.278,-.035,.805),119),
}
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

p=argparse.ArgumentParser()
p.add_argument('--draft',action='store_true')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
assert sha(BASE)==SIGNATURE
bpy.ops.wm.open_mainfile(filepath=str(BASE))
s=bpy.context.scene
s.render.resolution_x,s.render.resolution_y=1700,1360
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.color_depth='16'
s.cycles.samples=88
s.cycles.adaptive_min_samples=12
s.cycles.adaptive_threshold=.015
s.cycles.use_denoising=True
s.render.use_persistent_data=True
c=s.camera
c.data.type='PERSP'
c.data.dof.use_dof=True
c.data.dof.aperture_fstop=6.3
c.data.dof.aperture_blades=9
dest=ROOT/('renders/previews/surfaces' if args.draft else 'renders/final/surfaces')
dest.mkdir(exist_ok=True,parents=True)
if args.draft:
 s.render.resolution_percentage=28
 s.cycles.samples=7
 s.cycles.adaptive_min_samples=3
 s.render.image_settings.color_depth='8'
for name,(position,look,lens) in VIEWS.items():
 c.location=position
 c.rotation_euler=(Vector(look)-c.location).to_track_quat('-Z','Y').to_euler()
 c.data.lens=lens
 c.data.dof.focus_distance=(c.location-Vector(look)).length
 bpy.context.view_layer.update()
 path=dest/(name+'.png')
 s.render.filepath=str(path)
 if not args.draft:
  bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/scenes'/('danskbot_surface_'+name+'.blend')))
 assert 'FINISHED' in bpy.ops.render.render(write_still=True)
 path.with_suffix('.json').write_text(json.dumps(dict(source=SIGNATURE,sha256=sha(path),name=name,lens=lens,samples=s.cycles.samples),indent=2))
assert sha(BASE)==SIGNATURE
