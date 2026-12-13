"""DanskBot One — Kopfrevision 2 mit statischer Winkpose.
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
from mathutils import Vector, Matrix

ROOT = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser()
parser.add_argument('--render', action='store_true')
parser.add_argument('--views', default='front,hero_34,head_front,head_34,head_side,wave')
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
lens=material('DB_Optical_Glass',(.001,.008,.011),.12,.05)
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
# Revision 2: integrated helmet surfaces, with a shared visor / shell boundary.
# Rounded-rectangle contours built as radial quad strips, not intersecting primitives.
head_z=1.617
face_z=1.623
N=96

def contour(a,rx,rz,cz,power=.76):
    c,t=math.cos(a),math.sin(a)
    return rx*math.copysign(abs(c)**power,c),cz+rz*math.copysign(abs(t)**power,t)

def face_depth(x,z):
    r=(abs(x/.087)**(2/.76)+abs((z-face_z)/.085)**(2/.76))**(.76/2)
    return -.112+.029*r*r

def radial_surface(name,rings,mat,col):
    vertices=[]
    for rx,rz,cz,y in rings:
        for j in range(N):
            x,z=contour(2*math.pi*j/N,rx,rz,cz)
            vertices.append((x,y,z))
    faces=[]
    for i in range(len(rings)-1):
        for j in range(N):faces.append(((i+1)*N+j,(i+1)*N+(j+1)%N,i*N+(j+1)%N,i*N+j))
    if rings[0][0]<.001:faces.append(tuple(range(N)))
    if rings[-1][0]<.001:faces.append(tuple(reversed(range((len(rings)-1)*N,len(rings)*N))))
    o=mesh(name,vertices,faces,mat,col,sub=1)
    thickness=o.modifiers.new('Shell wall','SOLIDIFY');thickness.thickness=.0015
    return o
# The visor forms a continuous shallow convex optical surface.
radial_surface('Black_Visor',[(.0001,.0001,face_z,-.112)]+[(.087*r,.085*r,face_z,-.112+.029*r*r) for r in [.10,.25,.45,.65,.82,.94,1]],visor,'Visor')
radial_surface('Visor_Perimeter_Gasket',[(.087,.085,face_z,-.083),(.0885,.0865,face_z,-.081)],graphite,'Head')
radial_surface('Head_Front_Ceramic_Rim',[(.0885,.0865,face_z,-.081),(.092,.09,face_z,-.078),(.103,.108,head_z,-.055),(.108,.116,head_z,-.016),(.107,.117,head_z,.003)],white,'Head')
radial_surface('Head_Rear_Shell',[(.107,.117,head_z,.003),(.105,.115,head_z,.022),(.094,.106,head_z,.06),(.073,.087,head_z,.086),(.04,.05,head_z,.101),(.0001,.0001,head_z,.107)],white,'Head')
# Continuous crown material boundary in local generated coordinates (stable under posing).
crown=white.copy();crown.name='DB_Head_TwoTone'
nt=crown.node_tree
tex=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ')
cut=nt.nodes.new('ShaderNodeMath');cut.operation='GREATER_THAN';cut.inputs[1].default_value=.865
mixcol=nt.nodes.new('ShaderNodeMixRGB');mixcol.inputs[1].default_value=(.72,.69,.63,1);mixcol.inputs[2].default_value=(.10,.105,.11,1)
nt.links.new(tex.outputs['Generated'],sep.inputs[0]);nt.links.new(sep.outputs['Z'],cut.inputs[0]);nt.links.new(cut.outputs[0],mixcol.inputs[0]);nt.links.new(mixcol.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
for name in ['Head_Front_Ceramic_Rim','Head_Rear_Shell']:
    bpy.data.objects[name].data.materials[0]=crown
for x in [-.027,0,.027]:
    z=1.678;y=face_depth(x,z)-.002
    disc('Camera_Bezel',(x,y,z),.0055,.002,graphite,'Head_Elements','Y')
    disc('Camera_Lens',(x,y-.0015,z),.0035,.0015,lens,'Head_Elements','Y')
    ellipsoid('Lens_Catchlight',(x-.001,y-.0027,z+.0013),(.0006,.0005,.0006),metal,'Head_Elements')
for side in [-1,1]:
    disc('Ear_Mount',(side*.104,.018,1.615),.059,.008,graphite,'Head_Elements')
    disc('Ear_Ceramic',(side*.109,.018,1.615),.057,.008,white,'Head_Elements')
    disc('Ear_Inner_Gasket',(side*.114,.018,1.615),.0475,.003,graphite,'Head_Elements')
    disc('Ear_Center',(side*.116,.018,1.615),.0395,.002,graphite,'Head_Elements')
    pts=[(side*.117,.018+.044*math.cos(a*2*math.pi/96),1.615+.044*math.sin(a*2*math.pi/96)) for a in range(97)]
    line('Ear_Light_Ring',pts,.0017)
# Dielectric dark visor: restrained reflections instead of a metallic mirror face.
bsdf=visor.node_tree.nodes.get('Principled BSDF')
bsdf.inputs['Base Color'].default_value=(.0015,.002,.0025,1)
bsdf.inputs['Metallic'].default_value=0
bsdf.inputs['Roughness'].default_value=.16
bsdf.inputs['Coat Weight'].default_value=.01
bsdf.inputs['IOR'].default_value=1.25
bsdf.inputs['Specular IOR Level'].default_value=.12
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
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='RECTANGLE';data.size=size*.65;data.size_y=size
    o=bpy.data.objects.new(name,data);cols['Studio'].objects.link(o);o.location=loc;aim(o,(0,0,1))
cameras={}
for name,loc,target,scale in [
 ('front',(0,-8,1.20),(0,0,.88),2.04),
 ('side',(8,0,1.20),(0,0,.88),2.04),
 ('back',(0,8,1.20),(0,0,.88),2.04),
 ('hero_34',(2.7,-4.5,2.1),(0,0,.88),2.04),
 ('head_front',(0,-3,1.64),(0,-.01,1.615),.38),
 ('head_34',(.8,-1.3,1.9),(0,0,1.61),.40),
 ('head_side',(3,0,1.64),(0,0,1.615),.40),
 ('wave',(2.2,-5,2.05),(.10,0,.9),2.08)]:
    data=bpy.data.cameras.new(name);o=bpy.data.objects.new('Camera_'+name,data);cols['Studio'].objects.link(o)
    o.location=loc;aim(o,target);data.type='ORTHO';data.ortho_scale=scale;cameras[name]=o

base_matrices={o.name:o.matrix_world.copy() for c in cols.values() if c.name!='Studio' for o in c.objects}
def around(pivot,angle,axis):
    return Matrix.Translation(Vector(pivot)) @ Matrix.Rotation(math.radians(angle),4,axis) @ Matrix.Translation(-Vector(pivot))
def pose(waving=False):
    for name,matrix in base_matrices.items():bpy.data.objects[name].matrix_world=matrix.copy()
    if not waving:return
    shoulder=around((.181,0,1.357),-55,'Y')
    elbow=around((.241,0,1.093),-105,'Y')
    for name in base_matrices:
        o=bpy.data.objects[name]
        if name in ['Shoulder_Cap_R','Upper_Arm_R','Elbow_Core_R','Elbow_Axle_R']:
            o.matrix_world=shoulder @ base_matrices[name]
        elif name in ['Forearm_R','Wrist_R','Palm_R','Forearm_Light_R'] or name.startswith(('R_Finger','R_Thumb')):
            o.matrix_world=shoulder @ elbow @ base_matrices[name]
        elif name in ['Shoulder_Cap_L','Upper_Arm_L','Elbow_Core_L','Elbow_Axle_L','Forearm_L','Wrist_L','Palm_L','Forearm_Light_L'] or name.startswith(('L_Finger','L_Thumb')):
            o.matrix_world=around((-.181,0,1.357),8,'Y') @ base_matrices[name]
    for c in ['Head','Visor','Head_Elements']:
        for o in cols[c].objects:o.matrix_world=around((0,0,1.48),-7,'Y') @ around((0,0,1.48),-8,'Z') @ base_matrices[o.name]
    for o in cols['Light_Accents'].objects:
        if o.name.startswith('Ear_Light_Ring'):
            o.matrix_world=around((0,0,1.48),-7,'Y') @ around((0,0,1.48),-8,'Z') @ base_matrices[o.name]
    bpy.context.view_layer.update()
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=args.samples;scene.cycles.use_denoising=True
scene.render.resolution_x=int(args.resolution*.75);scene.render.resolution_y=args.resolution;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
scene.view_settings.view_transform='AgX';scene.view_settings.exposure=.45
scene.camera=cameras['hero_34']
scene['Design_reference']='assets/reference/danskbot_design_sheet.png'
scene['Status']='Kopfrevision 2 — visuelle Freigabe ausstehend'
scene['Scale_assumption']='ca. 1,75 m; konzeptioneller Maßstab'
output=ROOT/'blender/models/danskbot_master.blend'
scene.render.filepath=str(ROOT/'renders/previews/danskbot_hero_34.png')
bpy.ops.wm.save_as_mainfile(filepath=str(output))
print('MODEL_SAVED',len(bpy.data.objects),str(output),flush=True)
if args.render:
    for name in args.views.split(','):
        pose(name=='wave')
        scene.camera=cameras[name]
        scene.render.filepath=str(ROOT/f'renders/previews/danskbot_v2_{name}.png')
        bpy.ops.render.render(write_still=True)
        if name=='wave':bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/scenes/danskbot_wave.blend'))
        print('RENDER_SAVED',name,flush=True)
    pose(False)
    scene.camera=cameras['hero_34']
    bpy.ops.wm.save_as_mainfile(filepath=str(output))
