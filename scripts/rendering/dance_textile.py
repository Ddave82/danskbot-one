"""Low-arm rhythm study and hand detail, preserving older studio files."""
import bpy,math,json,hashlib,sys
from pathlib import Path
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts/modeling'))
import hands_textile
BASE=ROOT/'blender/scenes/danskbot_studio_v6_7_1.blend'
SIGN='2ee3e8f847f61bf4f94bd888b3d548c9249d78459e4d56866b3dcbfddd65150d'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(BASE)==SIGN
bpy.ops.wm.open_mainfile(filepath=str(BASE));s=bpy.context.scene
hands_textile.build()
bpy.context.view_layer.update()
obs=bpy.data.objects
# Keep both feet planted. The upper body carries the rhythm with a small twist.
hips=[obs['V6_Hip_Pivot_'+x] for x in ('R','L')]
root=bpy.data.objects.new('Dance | upper body',None);s.collection.objects.link(root);root.location=(0,0,.94)
bpy.context.view_layer.update()
selected={obs[n] for n in ['V6_Shoulder_Pivot_R','V6_Shoulder_Pivot_L','V6_4_Head_Yaw_Anchor']}
for o in list(s.objects):
 if o.type in ('MESH','CURVE') and not any(c.name=='Studio' for c in o.users_collection):
  if min((o.matrix_world@Vector(v)).z for v in o.bound_box)>.95:selected.add(o)
for o in selected:
 parent=o.parent;covered=False
 while parent:
  if parent in selected:covered=True;break
  parent=parent.parent
 if not covered:
  matrix=o.matrix_world.copy();o.parent=root;o.matrix_world=matrix
for side in ('R','L'):
 for name in ('Elbow_Core_','Elbow_Axle_'):
  part=obs.get(name+side)
  if part:
   m=part.matrix_world.copy();part.parent=obs['V6_Elbow_Pivot_'+side];part.matrix_world=m
rest={n:o.rotation_euler.copy() for n,o in obs.items() if 'Pivot' in n or 'Anchor' in n}
for f in range(1,50):
 t=(f-1)/48*math.tau
 root.rotation_euler=(math.radians(1.2)*math.sin(t*2),0,math.radians(4)*math.sin(t))
 root.keyframe_insert('rotation_euler',frame=f)
 for side,k in [('R',1),('L',-1)]:
  for part,axis,angle in [('Shoulder',0,-7-5*math.sin(t*2+k*.5)),('Shoulder',1,-k*(4+2*math.cos(t))),('Elbow',0,-12-6*math.sin(t*2+k*.8)),('Wrist',2,k*7*math.sin(t*2))]:
   o=obs['V6_'+part+'_Pivot_'+side];o.rotation_euler[axis]=rest[o.name][axis]+math.radians(angle);o.keyframe_insert('rotation_euler',index=axis,frame=f)
 yaw=obs['V6_4_Head_Yaw_Anchor'];yaw.rotation_euler.z=rest[yaw.name].z+math.radians(6)*math.sin(t-.3);yaw.keyframe_insert('rotation_euler',frame=f)
 tilt=obs['V6_4_Head_Tilt_Anchor'];tilt.rotation_euler.x=rest[tilt.name].x+math.radians(3)*math.sin(t*2);tilt.keyframe_insert('rotation_euler',frame=f)
s.frame_start,s.frame_end=1,49;s.render.fps=16;s.frame_set(1)
c=s.camera;c.location=(1,-3.5,1.31);c.rotation_euler=(Vector((.025,0,.88))-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=1.99;c.data.dof.use_dof=False
s.render.resolution_x,s.render.resolution_y=960,1200;s.render.resolution_percentage=100
s.cycles.samples=16;s.cycles.adaptive_min_samples=5;s.cycles.adaptive_threshold=.024;s.cycles.use_denoising=True;s.cycles.use_animated_seed=False
s.render.use_persistent_data=True;s.render.image_settings.file_format='WEBP';s.render.image_settings.color_mode='RGB';s.render.image_settings.quality=96
draft='--draft' in sys.argv;detail='--detail' in sys.argv
folder=ROOT/('renders/previews/dance_textile' if draft else 'renders/final/dance_textile');folder.mkdir(exist_ok=True,parents=True)
if detail:
 print('HAND_POSITION',[(n,tuple(bpy.data.objects[n].matrix_world.translation)) for n in ['V6_Wrist_Pivot_R','Textile palm R']])
 c.data.type='PERSP';target=obs['V6_Wrist_Pivot_R'].matrix_world.translation+Vector((0,0,-.075));c.location=target+Vector((.24,-.72,.17));c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=110
 s.render.resolution_x,s.render.resolution_y=1500,1200;s.cycles.samples=64;s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='16'
if draft:s.render.resolution_percentage=40;s.cycles.samples=6;s.cycles.adaptive_min_samples=3;s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='8'
dest=ROOT/('blender/scenes/danskbot_textile_hand_study.blend' if detail else 'blender/animations/danskbot_dance_textile.blend')
if not draft:bpy.ops.wm.save_as_mainfile(filepath=str(dest))
fixed={n:obs[n].matrix_world.copy() for n in ['Foot_Sole_R','Foot_Sole_L','Patella_R','Patella_L']}
for f in ([1] if detail else [1,13,25,37,49] if draft else range(1,50)):
 s.frame_set(f);bpy.context.view_layer.update()
 assert all(obs[n].matrix_world==m for n,m in fixed.items())
 file=folder/(('hand' if detail else f'dance-{f:02d}')+('.png' if draft or detail else '.webp'))
 s.render.filepath=str(file);assert 'FINISHED' in bpy.ops.render.render(write_still=True)
 file.with_suffix('.json').write_text(json.dumps(dict(frame=f,source=SIGN,sha256=sha(file),samples=s.cycles.samples,matrix=[list(r) for r in c.matrix_world]),indent=2))
assert sha(BASE)==SIGN
