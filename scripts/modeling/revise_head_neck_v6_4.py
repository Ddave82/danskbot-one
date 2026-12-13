"""V6.4: reproduzierbare Materialvorschläge und äußere Halssegmente.
Blender -b --factory-startup --python this.py [-- --render --views ... --variant A|B]
Keine Bewegung, keine innere Mechanik; alle Maße sind Modellierungsannahmen.
"""
import argparse,sys,math,shutil,json,hashlib
from pathlib import Path
import bpy,bmesh
from mathutils import Vector
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(Path(__file__).parent))
import surface_geometry_v5 as geo
p=argparse.ArgumentParser()
p.add_argument('--render',action='store_true');p.add_argument('--baseline',action='store_true');p.add_argument('--draft',action='store_true')
p.add_argument('--variant',choices=['A','B'],default='A')
p.add_argument('--views',default='head_34,head_side,head_front,head_neck_detail,neck_chest_detail,full_34')
a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
base=R/'blender/models/danskbot_master_v6_3.blend';archive=base.with_name('danskbot_master_v6_3_archive.blend');dest=base.with_name('danskbot_master_v6_4.blend')
if not archive.exists():shutil.copy2(base,archive)
assert archive.read_bytes()==base.read_bytes(),'V6.3 archive differs; stop'
loaded_path=archive if a.baseline or not a.render else dest
bpy.ops.wm.open_mainfile(filepath=str(loaded_path))
loaded_hash=hashlib.sha256(loaded_path.read_bytes()).hexdigest()
print('LOADED_MODEL_SHA256',loaded_hash,flush=True)
s=bpy.context.scene
variants={'A':('V6_4_Warm_Titanium_Grey',(.055,.049,.040),.46,.04),'B':('V6_4_Soft_Graphite_Pearl',(.014,.014,.012),.44,.06)}

def parent_keep(o,parent):
 bpy.context.view_layer.update();w=o.matrix_world.copy();o.parent=parent;o.matrix_world=w;bpy.context.view_layer.update()

def empty(name,pos,parent=None):
 o=bpy.data.objects.new(name,None);bpy.data.collections['Joints'].objects.link(o);o.location=pos;o.empty_display_size=.015
 o['status']='Transform anchor only; motion range and mechanism not engineered'
 if parent:parent_keep(o,parent)
 return o

# A shared curved profile yields coherent external segmentation instead of stacked primitives.
rows=[(1.435,.049,.046,.008),(1.442,.050,.047,.008),(1.453,.044,.042,.009),(1.472,.037,.036,.011),(1.492,.036,.035,.013),(1.514,.039,.037,.015),(1.536,.041,.039,.016)]
def point(z,t,inset=0):
 rx,ry,cy=geo.interpolate(rows,z)
 # The rear shoulders of the shroud are slightly fuller than its anterior face.
 return ((rx-inset)*math.sin(t),cy-(ry-inset)*math.cos(t),z)
def surface_tree(name):
 from mathutils.bvhtree import BVHTree
 ob=bpy.data.objects[name];ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh()
 tree=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(f.vertices) for f in me.polygons]);ev.to_mesh_clear();return tree
head_tree=surface_tree('Head_Ceramic_Shell');torso_tree=surface_tree('Torso_Back_Shell')
def head_limit(t,inset=0):
 # Iterated upward rays find the existing underside; include both wall surfaces.
 z=1.53
 for _ in range(5):
  heights=[]
  for dr in [inset,inset+.0015,inset+.003]:
   x,y,_=point(z,t,dr);hit=head_tree.ray_cast(Vector((x,y,1.46)),Vector((0,0,1)),.16)[0]
   if hit:heights.append(hit.z)
  if not heights:raise RuntimeError('No head seat surface')
  z=min(heights)
 return z

def torso_limit(t):
 z=1.439
 for _ in range(6):
  heights=[]
  for inset in [-.001,-.0005,0,.0005,.001]:
   x,y,_=point(z,t,inset);hit=torso_tree.ray_cast(Vector((x,y,1.48)),Vector((0,0,-1)),.12)[0]
   if hit:heights.append(hit.z)
  z=max(heights)+.0007 if heights else 1.438
 return z

def cut(t):return 1.463+.026*math.sin(t)**2+.008*(1-math.cos(t))/2

def shell(name,lo,hi,t0=-math.pi,t1=math.pi,inset=0,thickness=.002):
 nu=36;nv=max(36,round(160*(t1-t0)/math.tau));closed=abs(t1-t0-math.tau)<1e-6
 count=nv if closed else nv+1;vs=[];fs=[]
 for k in range(2):
  for i in range(nu+1):
   u=i/nu
   for j in range(count):
    t=t0+(t1-t0)*j/nv;z=lo(t)*(1-u)+hi(t)*u
    vs.append(point(z,t,inset+k*thickness))
 N=(nu+1)*count
 for i in range(nu):
  for j in range(nv):
   nj=(j+1)%count;f=(i*count+j,i*count+nj,(i+1)*count+nj,(i+1)*count+j)
   fs+=[f,tuple(N+x for x in reversed(f))]
 for i in [0,nu]:
  for j in range(nv):
   x=i*count+j;y=i*count+(j+1)%count;fs.append((x,y,N+y,N+x))
 if not closed:
  for j in [0,nv]:
   for i in range(nu):
    x=i*count+j;y=(i+1)*count+j;fs.append((x,y,N+y,N+x))
 ob=geo.objmesh(name,vs,fs,bpy.data.materials['V6_4_Neck_Graphite'],'Joints')
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free()
 for f in ob.data.polygons:f.use_smooth=f.index<nu*nv*2
 # Small angle-limited edge fillets soften real shell rims; no displacement/noise.
 be=ob.modifiers.new('Precision rim fillet 0.25 mm','BEVEL');be.width=.00025;be.segments=3;be.limit_method='ANGLE';be.angle_limit=.7
 ob['wall_m']=thickness;ob['status']='External concept shroud; no motor or internal drive'
 return ob

if not a.render:
 for key,(name,color,rough,metal) in variants.items():
  m=geo.material(name,color,rough,metal);m.use_fake_user=True
  bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Coat Weight'].default_value=.06 if key=='B' else .025;bs.inputs['Coat Roughness'].default_value=.42;bs.inputs['Specular IOR Level'].default_value=.22;bs.inputs['IOR'].default_value=1.45
  m['status']='Material proposal '+key+'; visual approval pending'
 cap=bpy.data.objects['Head_Crown'];cap.data.materials[0]=bpy.data.materials[variants['A'][0]]
 for o in list(bpy.data.objects):
  if o.name=='Neck' or o.name.startswith('Neck_Segment_Seam'):bpy.data.objects.remove(o,do_unlink=True)
 neckmat=geo.material('V6_4_Neck_Graphite',(.021,.022,.020),.44,.04)
 neckmat.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.28
 root=empty('V6_4_Neck_Base_Anchor',(0,.008,1.438))
 yaw=empty('V6_4_Head_Yaw_Anchor',(0,.015,1.516),root)
 tilt=empty('V6_4_Head_Tilt_Anchor',(0,.015,1.528),yaw)
 # Detached control anchors are prepared, not an operational rig. Head world geometry stays exact.
 tilt['planned_axis']='Local X tilt; no limits validated';yaw['planned_axis']='Local Z yaw; no limits validated'
 socket=shell('V6_4_Neck_Base_Socket',torso_limit,lambda t:1.447,inset=-.001)
 lower=shell('V6_4_Neck_Lower_Shroud',lambda t:1.4478,lambda t:cut(t)-.0004)
 front=shell('V6_4_Neck_Upper_Front',lambda t:cut(t)+.0004,lambda t:head_limit(t)-.006,-1.08,1.08)
 rear=shell('V6_4_Neck_Upper_Rear',lambda t:cut(t)+.0004,lambda t:head_limit(t)-.006,1.098,math.tau-1.098)
 bearing=shell('V6_4_Head_Seat',lambda t:head_limit(t)-.0052,lambda t:head_limit(t,.003)-.0005,inset=.003,thickness=.003)
 for ob in [socket,lower]:parent_keep(ob,root)
 for ob in [front,rear]:parent_keep(ob,yaw)
 parent_keep(bearing,tilt)
 liner=shell('V6_4_Neck_Recessed_Seam_Back',lambda t:1.445,lambda t:head_limit(t,.0075)-.0006,inset=.0075,thickness=.001)
 parent_keep(liner,root)
 liner['status']='Recessed external seam backing only, not internal mechanism or motor'
 # Head group connects through nested anchors while retaining the separate cover lift anchor.
 headobjects=[o for o in s.objects if any(c.name in ['Head','Head_Elements','Visor'] for c in o.users_collection) or o.name.startswith('Ear_Light_Ring')]
 for ob in headobjects:
  if ob.parent is None:parent_keep(ob,tilt)
 s['V6_4_status']='Visual review pending; A active for preview ONLY, both material proposals retained'
 s['V6_4_neck']='External segmented shrouds; head height unchanged; no mechanical or motion release'
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=128;s.cycles.use_denoising=True
 bpy.ops.wm.save_as_mainfile(filepath=str(dest))

configs={
 'head_34':((.8,-1.25,1.87),(0,-.008,1.589),.405),
 'head_side':((3,0,1.589),(0,-.008,1.589),.405),
 'head_front':((0,-3,1.589),(0,-.008,1.589),.405),
 'head_neck_detail':((.65,-1.05,1.57),(0,.003,1.505),.205),
 'neck_chest_detail':((.6,-1.1,1.67),(0,.004,1.438),.285),
 'full_34':((2.7,-4.5,1.95),(0,0,.87),1.98)}
if a.render:
 folder=R/'renders/previews'/('v6_4_draft' if a.draft else 'v6_4');folder.mkdir(parents=True,exist_ok=True)
 if not a.baseline:bpy.data.objects['Head_Crown'].data.materials[0]=bpy.data.materials[variants[a.variant][0]]
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=24 if a.draft else 128;s.cycles.use_denoising=True
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8' if a.draft else '16'
 s.render.resolution_percentage=100
 for view in a.views.split(','):
  pos,target,scale=configs[view]
  cam=bpy.data.objects.get('Camera_V6_4')
  if not cam:cam=bpy.data.objects.new('Camera_V6_4',bpy.data.cameras.new('V6_4'));bpy.data.collections['Studio'].objects.link(cam)
  cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=scale;s.camera=cam
  size=750 if a.draft else 1800;s.render.resolution_x=int(size*.75) if view=='full_34' else size;s.render.resolution_y=size
  bpy.data.objects['Studio_Floor'].hide_render=view!='full_34'
  prefix='danskbot_v6_3_matched_6_4_' if a.baseline else 'danskbot_v6_4_'+a.variant+'_'
  s.render.filepath=str(folder/(prefix+view+'.png'));bpy.ops.render.render(write_still=True)
  Path(s.render.filepath).with_suffix('.json').write_text(json.dumps({'model_sha256':loaded_hash,'source':str(loaded_path.relative_to(R)),'variant':'V6.3' if a.baseline else a.variant,'view':view,'camera_position':pos,'camera_target':target,'ortho_scale':scale,'samples':s.cycles.samples,'resolution':[s.render.resolution_x,s.render.resolution_y],'visual_release':False},indent=2))
