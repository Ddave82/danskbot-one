import bpy,bmesh,math,json,hashlib,shutil,sys,ast,argparse
from pathlib import Path
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(Path(__file__).parent));import surface_geometry_v5 as geo
p=argparse.ArgumentParser();p.add_argument('--render',action='store_true');p.add_argument('--baseline',action='store_true');p.add_argument('--draft',action='store_true');p.add_argument('--views',default='head_front,head_side,head_34,head_back,head_visor_detail,full_34,head_seam_detail');a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
base=R/'blender/models/danskbot_master_v6_2.blend';archive=R/'blender/models/danskbot_master_v6_2_archive.blend';dest=R/'blender/models/danskbot_master_v6_3.blend'
if not archive.exists():shutil.copy2(base,archive)
assert archive.read_bytes()==base.read_bytes()
bpy.ops.wm.open_mainfile(filepath=str(base if a.baseline or not a.render else dest));s=bpy.context.scene
if not a.render:
 # Reuse the exact V5/V6.2 common surface evaluator; no revision-script side effects.
 source=ast.parse((Path(__file__).parent/'revise_design_v5.py').read_text())
 for node in source.body:
  if isinstance(node,ast.FunctionDef) and node.name in ['smoothstep','head_point']:exec(compile(ast.Module(body=[node],type_ignores=[]),'head_surface','exec'))
 nf,nr,nz=96,128,150;n=nf+nr;vs=[];faces=[];kinds=[]
 for i in range(nz+1):
  u=i/nz;alpha=geo.interpolate(geo.head_rows,u)[-1]
  for j in range(n):
   th=-alpha+2*alpha*j/nf if j<=nf else alpha+(2*math.pi-2*alpha)*(j-nf)/nr
   shift=.085*abs(math.sin(th))**4*math.exp(-((u-.8)/.12)**2)
   vs.append(tuple(head_point(max(0,u-shift),th)))
 for i in range(nz):
  for j in range(n):
   faces.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
   u=(i+.5)/nz;alpha=geo.interpolate(geo.head_rows,u)[-1];th=-alpha+2*alpha*(j+.5)/nf if j<nf else alpha+(2*math.pi-2*alpha)*(j+.5-nf)/nr
   # Existing ring edges retained; side crown descends towards the ear flange.
   cut=.8
   kinds.append('cap' if u>=cut else ('visor' if j<nf and u>=.2 else 'shell'))
 faces.extend([tuple(reversed(range(n))),tuple(nz*n+j for j in range(n))]);kinds+=['shell','cap']
 for name in ['Head_Crown','Black_Visor','Head_Ceramic_Shell']:bpy.data.objects.remove(bpy.data.objects[name],do_unlink=True)
 capmat=bpy.data.materials['DB_Crown_Satin'].copy();capmat.name='V6_3_Crown_Graphite';bs=capmat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.018,.019,.020,1);bs.inputs['Metallic'].default_value=.24;bs.inputs['Roughness'].default_value=.30
 parts=geo.split_surface(vs,faces,kinds,[('cap','Head_Crown',capmat,'Head'),('visor','Black_Visor',bpy.data.materials['DB_Visor_Glass'],'Visor'),('shell','Head_Ceramic_Shell',bpy.data.materials['DB_White_Ceramic'],'Head')])
 for kind,ob in parts.items():
  # Small radial inset of boundary vertices creates a real controlled separating edge.
  bm=bmesh.new();bm.from_mesh(ob.data);bm.verts.ensure_lookup_table();boundary={v.index for e in bm.edges if e.is_boundary for v in e.verts}
  offsets={}
  for idx in boundary:
   v=bm.verts[idx];inside=[e.other_vert(v) for e in v.link_edges if e.other_vert(v).index not in boundary]
   if not inside:
    inside=list({e2.other_vert(e.other_vert(v)) for e in v.link_edges for e2 in e.other_vert(v).link_edges if e2.other_vert(e.other_vert(v)).index not in boundary})
   if inside:
    direction=sum((x.co-v.co for x in inside),Vector())
    if direction.length:offsets[idx]=direction.normalized()*.0003
  bm.free()
  for idx,delta in offsets.items():ob.data.vertices[idx].co+=delta
  # Explicit inward shell avoids unstable vertex-normal extrusion at concave visor corners.
  outer=[v.co.copy() for v in ob.data.vertices];N=len(outer);fs=[tuple(f.vertices) for f in ob.data.polygons]
  norms=[v.normal.copy() for v in ob.data.vertices]
  bm=bmesh.new();bm.from_mesh(ob.data);edges=[(e.verts[0].index,e.verts[1].index) for e in bm.edges if e.is_boundary];bm.free()
  inner=[q-(q-Vector((0,-.01,1.62))).normalized()*.0015 for q in outer]
  shellfaces=fs+[tuple(N+i for i in reversed(f)) for f in fs]+[(x,y,N+y,N+x) for x,y in edges]
  me=bpy.data.meshes.new(ob.name+'_ClosedShell');me.from_pydata(outer+inner,[],shellfaces)
  for mat in ob.data.materials:me.materials.append(mat)
  ob.data=me;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  for f in me.polygons:f.use_smooth=f.index<2*len(fs)
  me.update()
  ob['wall_thickness_m']=.0015;ob['status']='Concept housing; mechanical clearances not released'
  if kind=='cap':
   anchor=Matrix.Translation((0,.025,1.67));ob.data.transform(anchor.inverted());ob.matrix_world=anchor;ob['planned_opening']='Vertical lift +Z 0.08 m, then rearward +Y; concept only, no hinges or animation'
 # Preserve the sensor geometry and give the thin visible inlay a closed back.
 band=bpy.data.objects['Sensor_Brow_Inlay'];m=band.modifiers.new('Sensor band backing','SOLIDIFY');m.thickness=.00005;m.offset=-1
 anchor=bpy.data.objects.new('Head_Cover_Lift_Anchor',None);bpy.data.collections['Head'].objects.link(anchor);anchor.location=(0,.025,1.67);anchor.empty_display_size=.025
 bpy.context.view_layer.update();ob=bpy.data.objects['Head_Crown'];w=ob.matrix_world.copy();ob.parent=anchor;ob.matrix_world=w;bpy.context.view_layer.update()
 zone=bpy.data.objects.new('Head_Internal_Keepout_Concept',None);bpy.data.collections['Head'].objects.link(zone);zone.empty_display_type='CUBE';zone.location=(0,-.015,1.625);zone.scale=(.065,.065,.045);zone.hide_render=True;zone['status']='Provisional 130 x 130 x 90 mm envelope, no electronics or engineering approval'
 s['V6_3_status']='Head shell study; visual review pending; vertical lift concept only'
 bpy.ops.wm.save_as_mainfile(filepath=str(dest))
configs={'head_front':((0,-3,1.62),(0,-.01,1.62),.34),'head_side':((3,0,1.62),(0,-.01,1.62),.34),'head_34':((.8,-1.25,1.9),(0,-.015,1.62),.35),'head_back':((0,3,1.62),(0,0,1.62),.34),'head_visor_detail':((.3,-1,1.76),(0,-.10,1.665),.20),'head_seam_detail':((.6,-1,1.83),(.055,-.065,1.68),.15),'full_34':((2.7,-4.5,1.95),(0,0,.87),1.98)}
if a.render:
 folder=R/'renders/previews'/('v6_3_draft' if a.draft else 'v6_3');folder.mkdir(exist_ok=True,parents=True)
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=24 if a.draft else 96;s.cycles.use_denoising=True;s.render.image_settings.color_depth='8' if a.draft else '16';s.render.image_settings.file_format='PNG'
 for view in a.views.split(','):
  pos,target,scale=configs[view];cam=bpy.data.objects.get('Camera_V6_3')
  if not cam:cam=bpy.data.objects.new('Camera_V6_3',bpy.data.cameras.new('V6_3'));bpy.data.collections['Studio'].objects.link(cam)
  cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=scale;s.camera=cam
  size=700 if a.draft else 1500;s.render.resolution_x=int(size*.75) if view=='full_34' else size;s.render.resolution_y=size
  bpy.data.objects['Studio_Floor'].hide_render=view!='full_34';s.render.filepath=str(folder/(('danskbot_v6_2_matched_6_3_' if a.baseline else 'danskbot_v6_3_')+view+'.png'));bpy.ops.render.render(write_still=True)
