"""DanskBot One — reproduzierbare M1-Außenmodellstudie.
Blender 4.5: blender -b --factory-startup -P scripts/modeling/build_danskbot_base.py -- --render
Optionen: --resolution 1800 --samples 64; ohne --render nur Masterdatei erstellen.
X rechts, -Y vorne, Z oben; Meter. Parameter sind Modellierungsvorschläge.
Erzeugt eine eigenständige Szene mit DB_M1-Collection und setzt die aktive Szene zurück.
Im separaten Blender-Hintergrundprozess ausführen; vorhandene generierte Ausgaben werden ersetzt.
"""
import argparse
import math
from pathlib import Path
import sys
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser()
parser.add_argument('--render', action='store_true')
parser.add_argument('--resolution', type=int, default=1800)
parser.add_argument('--samples', type=int, default=64)
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
# Reproducible standalone production scene; no user scene is modified on disk.
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
master = bpy.data.collections.new('DB_M1')
scene.collection.children.link(master)
cols = {}
for name in ['Head','Visor','Head_Elements','Torso','Chest','Arms','Hands','Legs','Feet','Joints','Light_Accents','Studio']:
    col = bpy.data.collections.new(name)
    master.children.link(col)
    cols[name] = col

def assign(obj, name, mat, col):
    obj.name = name
    for c in list(obj.users_collection): c.objects.unlink(obj)
    cols[col].objects.link(obj)
    if mat: obj.data.materials.append(mat)
    if obj.type == 'MESH':
        for face in obj.data.polygons: face.use_smooth = True
    return obj

def material(name, color, roughness, metallic=0, emission=0):
    mat=bpy.data.materials.new(name); mat.use_nodes=True
    node=mat.node_tree.nodes.get('Principled BSDF')
    node.inputs['Base Color'].default_value=(*color,1)
    node.inputs['Roughness'].default_value=roughness
    node.inputs['Metallic'].default_value=metallic
    if emission:
        node.inputs['Emission Color'].default_value=(*color,1)
        node.inputs['Emission Strength'].default_value=emission
    return mat
white=material('DB_White_Ceramic',(.72,.69,.63),.38,.03)
graphite=material('DB_Graphite',(.018,.022,.024),.42,.2)
visor=material('DB_Visor_Glass',(.005,.008,.009),.115,.32)
visor.node_tree.nodes.get('Principled BSDF').inputs['Coat Weight'].default_value=.5
metal=material('DB_Brushed_Metal',(.25,.27,.28),.31,.85)
light=material('DB_Light_Warm',(1,.69,.35),.24,emission=3)
red=material('DB_Dannebrog_Red',(.55,.008,.017),.32)
flagwhite=material('DB_Dannebrog_White',(.9,.9,.86),.28)
lens=material('DB_Optical_Glass',(.008,.06,.08),.12,.6)
floor=material('DB_Studio_White',(.8,.79,.76),.65)

def mesh(name, vertices, faces, mat, col, sub=2):
    data=bpy.data.meshes.new(name+'_Mesh'); data.from_pydata(vertices,[],faces); data.update()
    obj=bpy.data.objects.new(name,data); cols[col].objects.link(obj); data.materials.append(mat)
    for poly in data.polygons: poly.use_smooth=True
    if sub:
        mod=obj.modifiers.new('Controlled subdivision','SUBSURF');mod.levels=sub;mod.render_levels=sub
    return obj

def loft(name, rings, mat, col, n=40, power=2.4):
    # (z, center_x, center_y, half_width, half_depth); custom superellipse sections.
    vertices=[]
    for z,x,y,rx,ry in rings:
        for j in range(n):
            a=2*math.pi*j/n
            c,s=math.cos(a),math.sin(a)
            vertices.append((x+rx*math.copysign(abs(c)**(2/power),c),y+ry*math.copysign(abs(s)**(2/power),s),z))
    faces=[tuple(reversed(range(n)))]
    for k in range(len(rings)-1):
        for j in range(n): faces.append((k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j))
    faces.append(tuple((len(rings)-1)*n+j for j in range(n)))
    return mesh(name,vertices,faces,mat,col)

def ellipsoid(name,loc,scale,mat,col):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=loc)
    o=assign(bpy.context.object,name,mat,col);o.scale=scale;return o

def box(name,loc,scale,mat,col,bevel=.004):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=assign(bpy.context.object,name,mat,col);o.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    mod=o.modifiers.new('Precision edge radii','BEVEL');mod.width=bevel;mod.segments=4
    o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o

def line(name,points,radius,mat=light,col='Light_Accents'):
    data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.bevel_depth=radius;data.bevel_resolution=4
    spline=data.splines.new('BEZIER');spline.bezier_points.add(len(points)-1)
    for b,p in zip(spline.bezier_points,points): b.co=p;b.handle_left_type='AUTO';b.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,data);cols[col].objects.link(o);data.materials.append(mat);return o

def disc(name,loc,radius,depth,mat,col,axis='X'):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=radius,depth=depth,location=loc)
    o=assign(bpy.context.object,name,mat,col)
    o.rotation_euler[1 if axis=='X' else 0]=math.pi/2
    mod=o.modifiers.new('Machined edges','BEVEL');mod.width=.002;mod.segments=3
    o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o

def panel(name,rings,mat,col,angle=1.1,back=False):
    # Surface follows independently shaped axial sections, not a flattened primitive.
    n=24;v=[]
    for z,rx,ry,cy in rings:
        for j in range(n+1):
            a=-angle+2*angle*j/n
            v.append((rx*math.sin(a),cy+(1 if back else -1)*ry*math.cos(a),z))
    f=[]
    for k in range(len(rings)-1):
        for j in range(n): f.append((k*(n+1)+j,k*(n+1)+j+1,(k+1)*(n+1)+j+1,(k+1)*(n+1)+j))
    o=mesh(name,v,f,mat,col)
    mod=o.modifiers.new('Shell thickness','SOLIDIFY');mod.thickness=.003
    return o

# Torso: shaped continuous volumes with independently removable chest surface.
loft('Torso_Back_Shell',[(1.045,0,0,.082,.065),(1.06,0,0,.094,.074),(1.14,0,0,.117,.085),(1.26,0,0,.149,.1),(1.36,0,0,.162,.10),(1.415,0,0,.14,.082),(1.435,0,0,.065,.061)],white,'Torso')
panel('Chest_Cover',[(1.058,.073,.079,0),(1.07,.097,.088,0),(1.16,.123,.106,0),(1.28,.153,.119,0),(1.37,.159,.113,0),(1.417,.134,.091,0),(1.431,.066,.067,0)],white,'Chest',angle=1.22)
loft('Waist_Flexure',[(.955,0,0,.086,.061),(.98,0,0,.104,.071),(1.045,0,0,.10,.07),(1.085,0,0,.089,.063)],graphite,'Joints')
loft('Pelvis_Frame',[(.845,0,0,.065,.056),(.88,0,0,.111,.075),(.96,0,0,.124,.078),(.995,0,0,.104,.069)],graphite,'Joints')
panel('Pelvis_Front',[(.844,.035,.058,0),(.86,.060,.078,0),(.92,.10,.087,0),(.95,.094,.083,0)],white,'Torso',angle=1.0)
loft('Neck',[(1.426,0,0,.041,.041),(1.44,0,0,.044,.045),(1.515,0,0,.041,.044),(1.535,0,0,.046,.046)],graphite,'Joints')
# Rounded head shell and large uninterrupted glossy face.
loft('Head_Casing',[(1.51,0,-.004,.055,.055),(1.525,0,-.004,.084,.073),(1.56,0,0,.104,.09),(1.64,0,0,.108,.098),(1.71,0,.003,.088,.085),(1.744,0,.004,.045,.049),(1.75,0,.004,.012,.016)],white,'Head',power=2.6)
panel('Black_Visor',[(1.542,.065,.094,-.015),(1.55,.089,.104,-.015),(1.61,.105,.113,-.014),(1.67,.101,.111,-.014),(1.704,.084,.103,-.014),(1.716,.059,.087,-.014)],visor,'Visor',angle=1.26)
for x in [-.033,0,.033]:
    disc('Camera_Bezel', (x,-.123,1.689),.011,.004,graphite,'Head_Elements','Y')
    disc('Camera_Lens',(x,-.126,1.689),.007,.003,lens,'Head_Elements','Y')
    ellipsoid('Lens_Catchlight',(x-.002,-.128,1.692),(.0014,.001,.0014),metal,'Head_Elements')
for side in [-1,1]:
    disc('Ear_Mount', (side*.104,.006,1.63),.065,.014,graphite,'Head_Elements')
    disc('Ear_Ceramic', (side*.113,.006,1.63),.061,.015,white,'Head_Elements')
    disc('Ear_Center',(side*.122,.006,1.63),.043,.006,metal,'Head_Elements')
    pts=[(side*.127,.006+.048*math.cos(a*2*math.pi/64),1.63+.048*math.sin(a*2*math.pi/64)) for a in range(65)]
    line('Ear_Light_Ring',pts,.0021)
# Raised inset flag; correct offset Nordic cross.
box('Dannebrog', (0,-.1175,1.365),(.048,.0018,.034),red,'Chest',.0006)
box('Flag_Horizontal',(0,-.1186,1.365),(.048,.001,.0045),flagwhite,'Chest',.0002)
box('Flag_Vertical',(-.008,-.1187,1.365),(.0045,.001,.034),flagwhite,'Chest',.0002)
for side in [-1,1]:
    suffix='L' if side<0 else 'R'
    line('Chest_Light_'+suffix,[(side*.119,-.069,1.245),(side*.102,-.082,1.21),(side*.087,-.081,1.15)],.002)
    # Shoulder cap, upper arm and tapered forearm have custom sectional profiles.
    ellipsoid('Shoulder_Joint_'+suffix,(side*.181,0,1.357),(.052,.056,.061),graphite,'Joints')
    loft('Shoulder_Cap_'+suffix,[(1.285,side*.202,-.007,.031,.048),(1.30,side*.21,-.007,.046,.063),(1.37,side*.201,-.007,.055,.068),(1.421,side*.181,-.007,.032,.048)],white,'Arms')
    loft('Upper_Arm_'+suffix,[(1.12,side*.237,0,.029,.035),(1.135,side*.236,0,.036,.042),(1.24,side*.221,0,.039,.045),(1.30,side*.209,0,.037,.046)],white,'Arms')
    ellipsoid('Elbow_Core_'+suffix,(side*.241,0,1.093),(.031,.036,.037),graphite,'Joints')
    disc('Elbow_Axle_'+suffix,(side*.257,0,1.093),.022,.033,metal,'Joints')
    loft('Forearm_'+suffix,[(.866,side*.278,-.005,.022,.027),(.88,side*.277,-.005,.028,.032),(.99,side*.259,0,.037,.043),(1.057,side*.248,0,.034,.04),(1.069,side*.247,0,.028,.034)],white,'Arms')
    line('Forearm_Light_'+suffix,[(side*.259,-.043,1.015),(side*.268,-.039,.96),(side*.275,-.032,.91)],.0016)
    ellipsoid('Wrist_'+suffix,(side*.28,-.005,.852),(.022,.026,.025),graphite,'Joints')
    loft('Palm_'+suffix,[(.778,side*.291,-.006,.028,.018),(.79,side*.29,-.006,.033,.022),(.828,side*.284,-.005,.028,.024),(.837,side*.283,-.005,.021,.02)],white,'Hands')
    # Four fingers with three phalanges; opposed thumb with two, each separate.
    for finger in range(4):
        x=side*(.269+finger*.014)
        length=[.065,.076,.07,.054][finger]
        z=.785
        for segment in range(3):
            step=length/3;y=-.008-segment*.005
            ellipsoid(f'{suffix}_Finger{finger+1}_Joint{segment}',(x,y,z),(.006,.007,.007),graphite,'Hands')
            loft(f'{suffix}_Finger{finger+1}_Segment{segment}',[(z-step,x,y-.004,.0045,.0055),(z-step+.003,x,y-.003,.006,.007),(z-.004,x,y,.006,.007)],white,'Hands',n=16,power=2)
            z-=step
    for seg in range(2):
        x=side*(.253-seg*.012);z=.807-seg*.023
        ellipsoid(f'{suffix}_Thumb_Joint{seg}',(x,-.003,z),(.009,.01,.009),graphite,'Hands')
        loft(f'{suffix}_Thumb_Segment{seg}',[(z-.022,x-side*.01,-.011,.007,.008),(z-.017,x-side*.006,-.008,.009,.009),(z-.004,x,-.004,.008,.009)],white,'Hands',n=20)
    ellipsoid('Hip_'+suffix,(side*.098,0,.874),(.058,.065,.061),graphite,'Joints')
    loft('Hip_Cover_'+suffix,[(.87,side*.118,0,.040,.065),(.91,side*.117,0,.047,.074),(.955,side*.102,0,.038,.066)],white,'Torso')
    loft('Thigh_'+suffix,[(.505,side*.123,0,.035,.044),(.53,side*.123,0,.043,.053),(.70,side*.118,0,.056,.067),(.82,side*.104,0,.052,.063),(.862,side*.1,0,.041,.051)],white,'Legs')
    ellipsoid('Knee_Core_'+suffix,(side*.123,0,.478),(.035,.042,.04),graphite,'Joints')
    disc('Knee_Axle_'+suffix,(side*.145,0,.478),.025,.028,metal,'Joints')
    box('Patella_'+suffix,(side*.123,-.04,.478),(.048,.016,.062),white,'Legs',.011)
    loft('Shin_'+suffix,[(.119,side*.129,0,.026,.032),(.14,side*.129,0,.033,.039),(.28,side*.127,.004,.046,.051),(.39,side*.125,.003,.043,.051),(.443,side*.123,0,.034,.04)],white,'Legs')
    line('Shin_Light_'+suffix,[(side*.123,-.050,.37),(side*.125,-.047,.29),(side*.128,-.039,.20)],.002)
    ellipsoid('Ankle_'+suffix,(side*.129,0,.104),(.029,.034,.028),graphite,'Joints')
    loft('Foot_Sole_'+suffix,[(.012,side*.129,-.041,.045,.099),(.017,side*.129,-.041,.051,.107),(.031,side*.129,-.041,.052,.107),(.037,side*.129,-.041,.05,.103)],graphite,'Feet',power=3.2)
    loft('Foot_Shell_'+suffix,[(.032,side*.129,-.041,.049,.103),(.043,side*.129,-.041,.051,.104),(.068,side*.129,-.038,.049,.099),(.10,side*.129,-.002,.033,.053),(.124,side*.129,.006,.026,.031)],white,'Feet',power=3)
    line('Foot_Heel_Light_'+suffix,[(side*(.129+.047),-.032,.039),(side*(.129+.047),.032,.039),(side*.129,.063,.039)],.0018)
panel('Pelvis_Back',[(.85,.055,.06,0),(.87,.085,.08,0),(.92,.112,.088,0),(.955,.102,.082,0)],white,'Torso',angle=1.14,back=True)
# Rear vent array and rear accent from the reference; no fictional internals.
for row in range(7):
    for column in range(7):
        x=(column-3)*.0058;z=1.325+row*.0056
        ellipsoid('Back_Vent', (x,.101,z),(.0014,.0016,.0014),graphite,'Torso')
line('Back_Light',[(-.04,.078,1.115),(0,.082,1.115),(.04,.078,1.115)],.0018)
# Set component origins around their bounds for later animation without changing appearance.
for col in cols.values():
    if col.name=='Studio': continue
    for obj in col.objects:
        if obj.type=='MESH':
            bpy.context.view_layer.objects.active=obj;obj.select_set(True)
            bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY',center='BOUNDS');obj.select_set(False)
# Studio: large floor, broad softboxes and physical indirect illumination.
bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,.008))
assign(bpy.context.object,'Studio_Floor',floor,'Studio')
world=bpy.data.worlds.new('DB_Studio_World');world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.8,.84,.9,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.8;scene.world=world
nt=world.node_tree
cam_bg=nt.nodes.new('ShaderNodeBackground');cam_bg.inputs[0].default_value=(1,1,1,1);cam_bg.inputs[1].default_value=1
ray=nt.nodes.new('ShaderNodeLightPath');mix=nt.nodes.new('ShaderNodeMixShader')
nt.links.new(ray.outputs['Is Camera Ray'],mix.inputs[0]);nt.links.new(nt.nodes['Background'].outputs[0],mix.inputs[1]);nt.links.new(cam_bg.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],nt.nodes['World Output'].inputs['Surface'])

def aim(obj,point): obj.rotation_euler=(Vector(point)-obj.location).to_track_quat('-Z','Y').to_euler()
for name,loc,power,size in [('Key',(-2,-3,3.4),450,3),('Fill',(2,-1,2),220,2.5),('Rim',(0,2,3),500,2.5)]:
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size
    o=bpy.data.objects.new(name,data);cols['Studio'].objects.link(o);o.location=loc;aim(o,(0,0,1))
cameras={}
for name,loc in [('front',(0,-8,1.20)),('side',(8,0,1.20)),('back',(0,8,1.20)),('hero_34',(2.7,-4.5,2.1))]:
    data=bpy.data.cameras.new(name);o=bpy.data.objects.new('Camera_'+name,data);cols['Studio'].objects.link(o)
    o.location=loc;aim(o,(0,0,.89));data.type='ORTHO';data.ortho_scale=2.04;cameras[name]=o
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=args.samples;scene.cycles.use_denoising=True
scene.render.resolution_x=int(args.resolution*.75);scene.render.resolution_y=args.resolution;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
scene.view_settings.view_transform='AgX';scene.view_settings.exposure=.45
scene.camera=cameras['hero_34']
scene['Design_reference']='assets/reference/danskbot_design_sheet.png'
scene['Status']='M1 Außenmodellstudie — visuelle Freigabe ausstehend'
scene['Scale_assumption']='ca. 1,75 m; konzeptioneller Maßstab'
output=ROOT/'blender/models/danskbot_master.blend'
scene.render.filepath=str(ROOT/'renders/previews/danskbot_hero_34.png')
bpy.ops.wm.save_as_mainfile(filepath=str(output))
print('MODEL_SAVED',len(bpy.data.objects),str(output),flush=True)
if args.render:
    for name,cam in cameras.items():
        scene.camera=cam;scene.render.filepath=str(ROOT/f'renders/previews/danskbot_{name}.png')
        bpy.ops.render.render(write_still=True)
        print('RENDER_SAVED',name,flush=True)
    scene.camera=cameras['hero_34'];bpy.ops.wm.save_as_mainfile(filepath=str(output))
