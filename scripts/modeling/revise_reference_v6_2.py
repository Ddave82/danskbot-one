"""V6.2: local editing of archived V6.1 cages; no whole-body generator.
Interactive shoulder selection/height study is recorded in v6_2_mesh_inspection.json.
Exact mirrored edits, narrow support loops and production renders are scripted.
"""
import argparse,json,hashlib,math,sys
from pathlib import Path
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser();p.add_argument('--render',choices=['clay','material']);p.add_argument('--baseline',action='store_true');p.add_argument('--draft',action='store_true');p.add_argument('--views',default='front,side,back,hero_34,shoulder_detail,waist_pelvis');a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
for f,h in json.loads((ROOT/'docs/revision_6_2_input_hashes.json').read_text()).items():
 assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==h,f
base=ROOT/'blender/models/danskbot_master_v6_1_archive.blend';dest=ROOT/'blender/models/danskbot_master_v6_2.blend'
bpy.ops.wm.open_mainfile(filepath=str(base if a.baseline or not a.render else dest));s=bpy.context.scene
changed=[]
def orient(ob):
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free();ob.data.update()
def putworld(ob,coords):
 inv=ob.matrix_world.inverted()
 for v,w in zip(ob.data.vertices,coords):v.co=inv@Vector(w)
 ob.data.update();changed.append(ob.name)
def world(ob):return [ob.matrix_world@v.co for v in ob.data.vertices]
if not a.render and not a.baseline:
 # Existing 33-vertex shoulder cages: correspondence preserved, no new primitive.
 old=[(.176,0,1.418),(.169,-.042,1.407),(.171,-.057,1.365),(.201,-.039,1.300),(.211,0,1.288),(.201,.038,1.303),(.172,.055,1.366),(.169,.040,1.407)]
 target=[(.174,0,1.427),(.158,-.050,1.418),(.154,-.067,1.366),(.184,-.050,1.308),(.225,0,1.301),(.185,.050,1.310),(.155,.065,1.366),(.158,.050,1.418)]
 for suffix,side in [('R',1),('L',-1)]:
  for stem in ['Shoulder_Cap_','Shoulder_Underlay_']:
   ob=bpy.data.objects[stem+suffix];vs=world(ob)
   for ring,r in enumerate([1,.96,.76,.43]):
    for j,(b,t) in enumerate(zip(old,target)):
     delta=Vector(t)-Vector(b);i=ring*8+j
     vs[i].x+=side*delta.x*r*r;vs[i].y+=delta.y*r;vs[i].z+=delta.z*r
   putworld(ob,vs)
  # Recess the exposed spherical connector behind the wrapping shell.
  ob=bpy.data.objects['Shoulder_Joint_'+suffix]
  for v in ob.data.vertices:v.co.y*=.91;v.co.z*=.94
  vs=world(ob)
  for q in vs:
   t=max(0,min(1,(1.350-q.z)/.040))
   q.z-=.020*t;q.x=side*(.181+(side*q.x-.181)*(1-.60*t)+.006*t);q.y*=1-.25*t
  putworld(ob,vs)
 # Re-profile existing four pelvic panel grids. Upper attachment stays fixed.
 for name in ['Pelvis_Front_Panel','Pelvis_Back_Panel','Pelvis_Side_R','Pelvis_Side_L']:
  ob=bpy.data.objects[name];vs=world(ob)
  for i,v in enumerate(vs):
   t=[0,.025,.25,.5,.75,.975,1][i//9];w=(1-t)**1.25
   if name in ['Pelvis_Front_Panel','Pelvis_Back_Panel']:
    v.x*=1-.52*w
    v.z-=.006*w*(abs(v.x)/.04)
   else:
    # Front/back skirt tips turn inwards, outer flank rises into thigh socket.
    u=abs((i%9)-4)/4
    v.x-=math.copysign(w*.014,v.x)
    v.z+=w*(-.004*(1-u)-.009*u)
  putworld(ob,vs)
 # Dark V-shaped seals bridge the now separated front/back and side shell rims.
 graphite=bpy.data.materials['V6_1_Satin_Graphite']
 for end in ['Front','Back']:
  central=bpy.data.objects['Pelvis_'+end+'_Panel'];cv=world(central)
  for side,suffix in [(1,'R'),(-1,'L')]:
   sideob=bpy.data.objects['Pelvis_Side_'+suffix];sv=world(sideob)
   # Select the matching rim using its actual world X/Y, robust to reversed back ordering.
   ci=min([0,8],key=lambda j:abs(cv[j].x-side*.04))
   si=min([0,8],key=lambda j:abs(sv[j].y-(-.07 if end=='Front' else .08)))
   verts=[]
   for k in range(7):
    c=cv[k*9+ci].copy();e=sv[k*9+si].copy()
    c0=c.copy();e0=e.copy();c=c0.lerp(e0,.08);e=e0.lerp(c0,.08)
    for q in [c,e]:q.y+=(.0045 if end=='Front' else -.0045)
    verts.extend([tuple(c),tuple(e)])
   faces=[(k*2,k*2+1,k*2+3,k*2+2) for k in range(6)]
   me=bpy.data.meshes.new('V6_2_Hip_V_Seal_'+end+'_'+suffix);me.from_pydata(verts,[],faces);me.materials.append(graphite)
   ob=bpy.data.objects.new(me.name,me);bpy.data.collections['Torso'].objects.link(ob);orient(ob)
   # Force outward front/back before inward wall.
   if sum(f.normal.y for f in me.polygons)*(-1 if end=='Front' else 1)<0:
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
   for f in me.polygons:f.use_smooth=True
   m=ob.modifiers.new('Seal contour subdivision','SUBSURF');m.levels=2;m.render_levels=2
   m=ob.modifiers.new('Seal wall','SOLIDIFY');m.thickness=.002;m.offset=-1
   changed.append(ob.name)
 # Local retopology of existing waist grid: insert support loops, not new body sections.
 ob=bpy.data.objects['Waist_Flexure'];src=world(ob);assert len(src)==338
 columns=sorted(set([float(i) for i in range(24)]+[j+d for j in [3,9,15,21] for d in [-.16,.075,.16]]))
 rows=list(range(7))+[6.40,6.44,6.48,6.52,6.56,6.60]+list(range(7,14))
 verts=[]
 for row in rows:
  k=int(row);f=row-k
  for col in columns:
   j=int(col);g=col-j
   def sample(r):return src[r*24+j].lerp(src[r*24+(j+1)%24],g)
   q=sample(k).lerp(sample(min(k+1,13)),f)
   # Gentle chevron follows the central chest drop; only the exposed transition.
   if 5<=row<=8:q.z+=.012*(abs(q.x)/.092)**1.5*math.sin(math.pi*(row-5)/3)
   around=min(abs(col-jj) for jj in [3,9,15,21])
   vertical=max(0,1-around/.075)*.0013 if 4<=row<=9 else 0
   horizontal=.0016 if 6.48<=row<=6.52 else 0
   inset=max(vertical,horizontal)
   radial=Vector((q.x,q.y-.005,0))
   if radial.length>0:q-=radial.normalized()*inset
   verts.append(tuple(q))
 n=len(columns);faces=[]
 for k in range(len(rows)-1):
  for j in range(n):faces.append((k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j))
 # Retain original two cap vertices and close the surface.
 for bottom,k in [(True,0),(False,len(rows)-1)]:
  idx=len(verts);verts.append(tuple(src[336 if bottom else 337]))
  for j in range(n):faces.append((idx,k*n+(j+1)%n,k*n+j) if bottom else (idx,k*n+j,k*n+(j+1)%n))
 me=bpy.data.meshes.new('Waist_Flexure_V6_2_LoopEdit');me.from_pydata([tuple(ob.matrix_world.inverted()@Vector(v)) for v in verts],[],faces)
 for mat in ob.data.materials:me.materials.append(mat)
 ob.data=me;orient(ob)
 for face in me.polygons:face.use_smooth=True
 changed.append(ob.name)
 # Retain the original hip bodies but flatten their visible frontal bulge locally.
 for suffix in ['L','R']:
  ob=bpy.data.objects['Hip_'+suffix]
  for v in ob.data.vertices:v.co.y*=.85;v.co.z*=.80
  changed.append(ob.name)
 s['V6_2_components']=json.dumps(changed);s['Status']='V6.2 reference study; visual review required; no release'
 s['V6_2_method']='Interactive shoulder cage study plus exact scripted local cage edits and inserted waist support loops; not full manual retopology'
 bpy.ops.wm.save_as_mainfile(filepath=str(dest))
 (ROOT/'docs/v6_2_control_meshes.json').write_text(json.dumps({n:{'vertices':[list(v.co) for v in bpy.data.objects[n].data.vertices],'faces':[list(f.vertices) for f in bpy.data.objects[n].data.polygons]} for n in changed},indent=2))
 print('V6_2_BUILD_COMPLETE',changed,flush=True)
if a.render:
 quality_draft=a.draft or a.render=='clay'
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=24 if quality_draft else 96;s.cycles.use_denoising=True
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8' if quality_draft else '16'
 folder=ROOT/'renders/previews'/('v6_2_draft' if a.draft else 'v6_2');folder.mkdir(exist_ok=True,parents=True)
 prefix='danskbot_'+('v6_1_matched_6_2' if a.baseline else 'v6_2')+'_'+a.render+'_'
 if a.render=='clay':
  mat=bpy.data.materials.new('V6_2_Neutral_Clay');mat.use_nodes=True;bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.32,.32,.32,1);bs.inputs['Roughness'].default_value=.32
  s.view_layers[0].material_override=mat
 size=800 if quality_draft else 1500
 for view in a.views.split(','):
  s.camera=bpy.data.objects['Camera_'+view];s.render.resolution_y=size;s.render.resolution_x=int(size*.75) if view in ['front','side','back','hero_34'] else size
  bpy.data.objects['Studio_Floor'].hide_render=view in ['shoulder_detail','waist_pelvis']
  s.render.filepath=str(folder/(prefix+view+'.png'));bpy.ops.render.render(write_still=True);print('V6_2_RENDER',prefix+view,flush=True)
 print('V6_2_RENDER_COMPLETE',flush=True)
