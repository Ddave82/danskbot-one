"""Blender 4.5 / DanskBot One. Build from the preserved V6.5 file, or render the saved study."""
import argparse, hashlib, json, math, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parents[2]
src=R/'blender/models/danskbot_master_v6_5.blend'
master=src.with_name('danskbot_master_v6_6.blend')
studio=R/'blender/scenes/danskbot_studio_v6_6.blend'
p=argparse.ArgumentParser()
p.add_argument('--build',action='store_true')
p.add_argument('--draft',action='store_true')
p.add_argument('--views',default='portrait,hero')
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(src)==json.loads((R/'renders/previews/validation_v6_5.json').read_text())['model_sha256']
bpy.ops.wm.open_mainfile(filepath=str(src if a.build else studio))
s=bpy.context.scene
objects=bpy.data.objects
assert objects['Head_Crown'].active_material.name=='V6_4_Soft_Graphite_Pearl'
def material(name,color,rough,metal=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    n=m.node_tree.nodes['Principled BSDF']
    for k,v in [('Base Color',(*color,1)),('Roughness',rough),('Metallic',metal),('Specular IOR Level',.32)]:
        n.inputs[k].default_value=v
    return m
def mesh(name,verts,faces,mat,parent,collection='Light_Accents'):
    me=bpy.data.meshes.new(name)
    me.from_pydata(verts,[],faces)
    bm=bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bm.calc_volume(signed=True)<0:
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    bm.to_mesh(me)
    bm.free()
    me.update()
    ob=objects.new(name,me)
    bpy.data.collections[collection].objects.link(ob)
    ob.parent=parent
    ob.matrix_parent_inverse=parent.matrix_world.inverted()
    me.materials.append(mat)
    for f in me.polygons:f.use_smooth=True
    return ob
def frame(strip):
    # Continuous slender satin bezel with a radiused section, registered to the existing lens.
    pts=[strip.matrix_world@v.co for v in strip.data.vertices]
    if len(pts)!=194:return
    rows=list(zip(pts[::2],pts[1::2]))
    verts=[];faces=[]
    for i,(l,r) in enumerate(rows):
        c=(l+r)/2
        cross=(r-l).normalized()
        tangent=(sum(rows[min(i+1,96)],Vector())-sum(rows[max(0,i-1)],Vector())).normalized()
        normal=cross.cross(tangent).normalized()
        if normal.y>0:normal.negate()
        for u,h in [(-1.56,-.00015),(-1.55,-.00005),(-1.35,.00003),(-1.07,.00004),(-.98,-.00006),(.98,-.00006),(1.07,.00004),(1.35,.00003),(1.55,-.00005),(1.56,-.00015)]:
            verts.append(c+(r-l)*(.5*u)+normal*h)
    for i in range(96):
        for j in range(10):
            k=i*10+j;q=i*10+(j+1)%10
            faces.append((k,q,q+10,k+10))
    faces.extend([tuple(range(10)),tuple(range(960,970))])
    return mesh('V66_Bezel_'+strip.name,verts,faces,trim,strip)
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,loc,target,power,width,height,color):
    d=bpy.data.lights.new(name,'AREA')
    d.shape='RECTANGLE';d.energy=power;d.size=width;d.size_y=height;d.color=color
    o=objects.new(name,d);bpy.data.collections['Studio'].objects.link(o);o.location=loc;aim(o,target)
def finish():
    for side,sign in [('R',1),('L',-1)]:
        for stem in ['Shoulder_Cap_','Shoulder_Underlay_']:
            o=objects[stem+side];assert len(o.data.vertices)==33
            w=o.matrix_world.copy();inv=w.inverted()
            for v in o.data.vertices:
                q=w@v.co
                # Extend the lower outer corner towards the upper arm. Keep the medial mount fixed.
                t=min(1,max(0,(1.365-q.z)/.06))
                lateral=min(1,max(0,(sign*q.x-.155)/.074))
                q.z-=.002*t*t*lateral
                q.x+=sign*(.0045+.005*t*lateral)
                q.y*=1+.025*t
                v.co=inv@q
            o.data.update()
            for m in o.modifiers:
                if m.type=='SUBSURF':m.levels=m.render_levels=3
        frame(objects['Chest_Light_'+str(sign)])
    for name in ['V6_Warm_Shell','DB_White_Ceramic']:
        m=bpy.data.materials[name]
        node=m.node_tree.nodes['Principled BSDF']
        node.inputs['Base Color'].default_value=(.645,.610,.56,1)
        node.inputs['Roughness'].default_value=.315
        node.inputs['Coat Weight'].default_value=.065
        node.inputs['Coat Roughness'].default_value=.34
    n=bpy.data.materials['DB_Light_Warm'].node_tree.nodes['Principled BSDF']
    n.inputs['Emission Color'].default_value=(1,.61,.29,1)
    n.inputs['Emission Strength'].default_value=3.0
    lid=objects['Chest_Service_Hatch']
    lid.data.materials.append(trim)
    for m in lid.modifiers:
        if m.type=='SOLIDIFY':m.material_offset_rim=len(lid.data.materials)-1
    s['V6_6_status']='Studio study | approved B and neck | no motion or design sign-off'
    bpy.context.view_layer.update()
def stage():
    for o in list(s.objects):
        if o.type=='LIGHT' or o.name=='Studio_Floor':objects.remove(o,do_unlink=True)
    # Continuous cove, aligned with the portrait camera. Floor just below the soles.
    floor=material('V66_Porcelain_Cove',(.43,.445,.46),.82)
    profile=[(-9,.011),(1.2,.011)]
    for i in range(1,65):
        t=i*math.pi/128
        profile.append((1.2+1.6*math.sin(t),.011+1.6*(1-math.cos(t))))
    profile.append((2.8,8))
    me=bpy.data.meshes.new('Studio cove')
    me.from_pydata([(x,y,z) for y,z in profile for x in (-12,12)],[],[(i,i+1,i+3,i+2) for i in range(0,len(profile)*2-2,2)])
    for f in me.polygons:f.use_smooth=True
    me.materials.append(floor)
    cove=objects.new('V66_Cove',me);bpy.data.collections['Studio'].objects.link(cove)
    cove.rotation_euler.z=.40
    world=bpy.data.worlds.new('V66_Daylight');world.use_nodes=True;s.world=world
    world.node_tree.nodes['Background'].inputs[1].default_value=.23
    area('Silk key',(-2.2,-2.1,2.95),(0,0,1.21),275,1.65,2.45,(1,.94,.88))
    area('Narrow return',(2.4,.15,1.8),(0,0,1.14),49,.48,2.25,(.85,.92,1))
    area('Back edge',(1.1,1.35,2.6),(0,0,1.28),175,.64,2.15,(1,.97,.94))
    area('Top diffusion',(-.5,.4,3.55),(0,0,1.2),85,1.6,1.15,(1,1,1))
    area('Cove wash',(-.62,.75,2.25),(-1.08,2.58,1.3),58,2.7,2.1,(1,1,1))
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.04
    for name,(position,target,lens) in views.items():
        d=bpy.data.cameras.new(name);cam=objects.new('V66_'+name,d)
        bpy.data.collections['Studio'].objects.link(cam);cam.location=position;aim(cam,target);d.lens=lens
    s.camera=objects['V66_hero']
    s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=144;s.cycles.use_denoising=True
    s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.012;s.cycles.adaptive_min_samples=16
    s.render.resolution_percentage=100;s.render.resolution_x=1500;s.render.resolution_y=2000
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='16'
views={'hero':((2.02,-4.55,1.31),(0,-.015,.875),88),'portrait':((.77,-1.56,1.61),(0,-.025,1.473),94),'profile':((1.85,-.03,1.54),(0,-.01,1.53),113)}
if a.build:
    trim=material('V66_Satin_Reveal',(.094,.082,.069),.35,.38)
    finish()
    bpy.ops.wm.save_as_mainfile(filepath=str(master))
    stage()
    bpy.ops.wm.save_as_mainfile(filepath=str(studio))
folder=R/'renders/previews'/('v6_6_draft' if a.draft else 'v6_6')
folder.mkdir(parents=True,exist_ok=True)
if a.draft:
    s.cycles.samples=12;s.cycles.adaptive_min_samples=4;s.render.resolution_x=480;s.render.resolution_y=640
for view in a.views.split(','):
    s.camera=objects['V66_'+view]
    s.render.filepath=str(folder/('danskbot_v6_6_'+view+'.png'))
    bpy.ops.render.render(write_still=True)
    Path(s.render.filepath).with_suffix('.json').write_text(json.dumps({'master':sha(master),'studio':sha(studio),'view':view,'max_samples':s.cycles.samples,'size':[s.render.resolution_x,s.render.resolution_y]},indent=2))
