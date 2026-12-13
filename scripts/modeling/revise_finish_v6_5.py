"""V6.5 finishing: selected material B, repaired shell sampling, seam backing.
No redesign of the approved neck. No internals or animations.
"""
import argparse,ast,hashlib,json,math,shutil,sys
from pathlib import Path
import bpy,bmesh,numpy as np
from mathutils import Vector
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(Path(__file__).parent))
import surface_geometry_v5 as geo
p=argparse.ArgumentParser();p.add_argument('--render',action='store_true');p.add_argument('--draft',action='store_true');p.add_argument('--baseline',action='store_true');p.add_argument('--views',default='head_34,head_side,head_front,crown_detail,shell_detail,full_34');a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
base=R/'blender/models/danskbot_master_v6_4.blend';archive=base.with_name('danskbot_master_v6_4_archive.blend');dest=base.with_name('danskbot_master_v6_5.blend')
if not archive.exists():shutil.copy2(base,archive)
assert base.read_bytes()==archive.read_bytes()
source=archive if not a.render or a.baseline else dest
bpy.ops.wm.open_mainfile(filepath=str(source));s=bpy.context.scene
sourcehash=hashlib.sha256(source.read_bytes()).hexdigest()
# Import only pure functions and their profile constants; never execute an older revision.
module=ast.parse((Path(__file__).parent/'revise_head_neck_v6_4.py').read_text())
for node in module.body:
 if isinstance(node,ast.FunctionDef) and node.name in ['parent_keep','point','surface_tree','head_limit','torso_limit','cut','shell']:
  exec(compile(ast.Module(body=[node],type_ignores=[]),'neck_helpers','exec'))
 elif isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id in ['rows','configs'] for t in node.targets):
  exec(compile(ast.Module(body=[node],type_ignores=[]),'neck_profiles','exec'))

def smoothstep(t):
 t=max(0,min(1,t));return t*t*(3-2*t)

def fix_white_sampling():
 ob=bpy.data.objects['Head_Ceramic_Shell'];N=len(ob.data.vertices)//2;n=224;nf=96;nz=150
 # Reconstruct the original UV-to-vertex map, retaining the exact seam vertices.
 faces=[]
 for i in range(nz):
  for j in range(n):
   if i<30 or (i<120 and j>=96):faces.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
 faces.append(tuple(range(n)))
 ids=sorted({v for f in faces for v in f});assert len(ids)==N
 world=ob.matrix_world.copy();inv=world.inverted();count=0;maxtravel=0
 for k,idx in enumerate(ids):
  i,j=divmod(idx,n);u=i/nz
  if not (.20<u<.50 and j>96):continue
  alpha=geo.interpolate(geo.head_rows,u)[-1]
  th=alpha+(math.tau-2*alpha)*(j-96)/128
  shift=.085*abs(math.sin(th))**4*math.exp(-((u-.8)/.12)**2);q=u-shift
  amp=.10*(abs(math.sin(th))/math.sin(1.10))**4
  orig=q+amp*math.exp(-((q-.20)/.10)**2)
  t=(q-.20)/.30;lo=.20+amp;hi=.50+amp*math.exp(-9)
  # Monotone Hermite redistribution follows the SAME analytic outer surface.
  m0=1; m1=1-60*amp*math.exp(-9)
  repaired=(2*t**3-3*t*t+1)*lo+(t**3-2*t*t+t)*.30*m0+(-2*t**3+3*t*t)*hi+(t**3-t*t)*.30*m1
  weight=smoothstep(min(j-96,224-j)/3)
  rho=orig*(1-weight)+repaired*weight
  pt=geo.head_point(rho,th);pt.x*=.975;pt.z-=.012+.010*smoothstep((pt.z-1.68)/.07)
  old=world@ob.data.vertices[k].co;maxtravel=max(maxtravel,(pt-old).length)
  ob.data.vertices[k].co=inv@pt
  inner=pt-(pt-Vector((0,-.01,1.62))).normalized()*.0015
  ob.data.vertices[N+k].co=inv@inner;count+=1
 ob.data.update()
 return {'redistributed_vertices':count,'max_sampling_travel_m':maxtravel,'note':'Tangential sample redistribution, not a silhouette displacement measure'}

def fair_white_patch():
 ob=bpy.data.objects['Head_Ceramic_Shell'];me=ob.data;N=len(me.vertices)//2
 fs=[tuple(f.vertices) for f in me.polygons if all(i<N for i in f.vertices)]
 edgecounts={}
 for f in fs:
  for j in range(len(f)):
   e=tuple(sorted((f[j],f[(j+1)%len(f)])));edgecounts[e]=edgecounts.get(e,0)+1
 boundary={x for e,k in edgecounts.items() if k==1 for x in e}
 pairs=np.array(list(edgecounts),dtype=np.int32);aa=np.concatenate((pairs[:,0],pairs[:,1]));bb=np.concatenate((pairs[:,1],pairs[:,0]));degree=np.bincount(aa,minlength=N)
 original=np.array([v.co[:] for v in me.vertices[:N]],dtype=np.float64);v=original.copy()
 dist=np.full(N,100);dist[list(boundary)]=0
 for _ in range(5):
  d=dist.copy();np.minimum.at(d,aa,dist[bb]+1);dist=d
 weight=np.minimum(dist/3,1.0);weight=weight*weight*(3-2*weight)
 wz=np.array([(ob.matrix_world@Vector(tuple(x))).z for x in original])
 weight*=np.array([smoothstep((z-1.55)/.018)*smoothstep((1.63-z)/.018) for z in wz])
 for _ in range(350):
  avg=np.zeros_like(v);np.add.at(avg,aa,v[bb]);avg/=degree[:,None];v+=.45*weight[:,None]*(avg-v)
 # Project redistributed samples onto the original analytic head surface.
 # This avoids the shrinkage of unconstrained Laplacian fairing.
 def surface(t,th):
  pt=geo.head_point(t,th);pt.x*=.975;pt.z-=.012+.010*smoothstep((pt.z-1.68)/.07);return pt
 world=ob.matrix_world.copy();inv=world.inverted()
 for k in np.flatnonzero(weight>0):
  target=world@Vector(tuple(v[k]));t=max(.01,min(.75,(target.z+.012-1.509)/.24));th=math.atan2(target.x/.105,-(target.y-.005)/.13)
  for _ in range(12):
   pt=surface(t,th);dt=(surface(t+.00001,th)-surface(t-.00001,th))/.00002;da=(surface(t,th+.00001)-surface(t,th-.00001))/.00002
   error=target-pt;A=dt.dot(dt);B=dt.dot(da);C=da.dot(da);D=dt.dot(error);E=da.dot(error);det=A*C-B*B
   if abs(det)<1e-15:break
   step_t=(D*C-E*B)/det;step_a=(E*A-D*B)/det
   t=max(.001,min(.79,t+max(-.05,min(.05,step_t))));th+=max(-.2,min(.2,step_a))
   if abs(step_t)+abs(step_a)<1e-7:break
  v[k]=tuple(inv@surface(t,th))
 delta=v-original
 for k,pt in enumerate(v):
  me.vertices[k].co=pt;me.vertices[N+k].co+=Vector(tuple(delta[k]))
 me.update()
 return {'max_correction_m':float(np.max(np.linalg.norm(delta,axis=1))),'fixed_rim_vertices':len(boundary)}

def fair_crown():
 ob=bpy.data.objects['Head_Crown'];me=ob.data;N=len(me.vertices)//2
 fs=[tuple(f.vertices) for f in me.polygons if all(i<N for i in f.vertices)]
 bm=bmesh.new();tmp=bpy.data.meshes.new('CrownFairingTemp');tmp.from_pydata([v.co[:] for v in me.vertices[:N]],[],fs);bm.from_mesh(tmp)
 bm.verts.ensure_lookup_table();boundary={v.index for e in bm.edges if e.is_boundary for v in e.verts};bm.free();bpy.data.meshes.remove(tmp)
 edges={tuple(sorted((f[j],f[(j+1)%len(f)]))) for f in fs for j in range(len(f))}
 pairs=np.array(list(edges),dtype=np.int32);aa=np.concatenate((pairs[:,0],pairs[:,1]));bb=np.concatenate((pairs[:,1],pairs[:,0]));degree=np.bincount(aa,minlength=N)
 original=np.array([v.co[:] for v in me.vertices[:N]],dtype=np.float64);v=original.copy()
 # Fixed rim and attenuated first rings preserve panel gaps and contact contours.
 dist=np.full(N,100);dist[list(boundary)]=0
 for _ in range(12):
  d=dist.copy();np.minimum.at(d,aa,dist[bb]+1);dist=d
 weight=np.minimum(dist/8,1.0);weight=weight*weight*(3-2*weight)
 # Local fairing below the cap's high dome; do not move the apex.
 wz=np.array([(ob.matrix_world@Vector(tuple(x))).z for x in original])
 weight*=np.clip((1.728-wz)/.018,0,1)
 for _ in range(100):
  avg=np.zeros_like(v);np.add.at(avg,aa,v[bb]);avg/=degree[:,None]
  v+=.42*weight[:,None]*(avg-v)
 # Restrict geometric correction to less than half a millimetre.
 delta=v-original;length=np.linalg.norm(delta,axis=1);delta*=np.minimum(1,.00045/np.maximum(length,1e-20))[:,None];v=original+delta
 for k,pt in enumerate(v):
  me.vertices[k].co=pt;me.vertices[N+k].co+=Vector(tuple(delta[k]))
 me.update()
 return {'max_vertex_correction_m':float(np.max(np.linalg.norm(delta,axis=1))),'fixed_rim_vertices':len(boundary)}

if not a.render:
 result={'white_sampling':fix_white_sampling(),'white_fairing':fair_white_patch(),'crown_fairing':fair_crown()}
 bpy.data.objects['Head_Crown'].data.materials[0]=bpy.data.materials['V6_4_Soft_Graphite_Pearl']
 bpy.data.materials['V6_4_Soft_Graphite_Pearl']['status']='Selected by user, 2026-11-24; V6.5 finish pending visual review'
 head_tree=surface_tree('Head_Ceramic_Shell');torso_tree=surface_tree('Torso_Back_Shell')
 # Recessed graphite bands occupy the existing open seam intervals, not the approved shells.
 sealmat=geo.material('V6_5_Seam_Graphite',(.009,.010,.009),.56,0)
 sealmat.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.15
 specs=[('V6_5_Upper_Perimeter_Backing',lambda t:head_limit(t)-.00510,lambda t:head_limit(t)-.00012,.0003,bpy.data.objects['V6_4_Head_Tilt_Anchor']),
        ('V6_5_Head_Contact_Insert',lambda t:head_limit(t,.003)-.00042,lambda t:head_limit(t,.003)-.00008,.003,bpy.data.objects['V6_4_Head_Tilt_Anchor']),
        ('V6_5_Base_Seam_Insert',lambda t:1.44708,lambda t:1.44772,.00015,bpy.data.objects['V6_4_Neck_Base_Anchor']),
        ('V6_5_Upper_Seam_Insert',lambda t:head_limit(t)-.00592,lambda t:head_limit(t)-.00528,.0002,bpy.data.objects['V6_4_Head_Yaw_Anchor'])]
 for name,lo,hi,inset,parent in specs:
  ob=shell(name,lo,hi,inset=inset,thickness=.0006 if name=='V6_5_Upper_Perimeter_Backing' else .001)
  ob.modifiers.clear();ob.data.materials[0]=sealmat;parent_keep(ob,parent)
  ob['status']='External recessed seam insert; no internal mechanics or validated seal'
 s['V6_5_status']='Material B and existing neck proportions selected by user; surface finish pending visual review'
 s['V6_4_status']='Historical proposal stage; superseded in this file by V6.5 selection B'
 bpy.ops.wm.save_as_mainfile(filepath=str(dest))
 (R/'renders/previews/v6_5_build_metrics.json').write_text(json.dumps(result,indent=2))
 print(json.dumps(result),flush=True)
configs.update({'crown_detail':((.6,-1,1.83),(.045,-.065,1.685),.20),'shell_detail':((1.2,-.7,1.65),(.06,-.048,1.579),.19)})
if a.render:
 folder=R/'renders/previews'/('v6_5_draft' if a.draft else 'v6_5');folder.mkdir(parents=True,exist_ok=True)
 bpy.data.objects['Head_Crown'].data.materials[0]=bpy.data.materials['V6_4_Soft_Graphite_Pearl']
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=32 if a.draft else 128;s.cycles.use_denoising=True
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8' if a.draft else '16';s.render.resolution_percentage=100
 for view in a.views.split(','):
  pos,target,scale=configs[view];cam=bpy.data.objects.get('Camera_V6_5')
  if not cam:cam=bpy.data.objects.new('Camera_V6_5',bpy.data.cameras.new('V6_5'));bpy.data.collections['Studio'].objects.link(cam)
  cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=scale;s.camera=cam
  size=800 if a.draft else 1800;s.render.resolution_x=int(size*.75) if view=='full_34' else size;s.render.resolution_y=size
  bpy.data.objects['Studio_Floor'].hide_render=view!='full_34'
  prefix='danskbot_v6_4_B_matched_6_5_' if a.baseline else 'danskbot_v6_5_B_'
  s.render.filepath=str(folder/(prefix+view+'.png'));bpy.ops.render.render(write_still=True)
  Path(s.render.filepath).with_suffix('.json').write_text(json.dumps({'model_sha256':sourcehash,'source':str(source.relative_to(R)),'material':'B','view':view,'camera_position':pos,'camera_target':target,'ortho_scale':scale,'samples':s.cycles.samples,'resolution':[s.render.resolution_x,s.render.resolution_y],'visual_release':False},indent=2))
