"""DanskBot One — Kopfrevision 3 mit statischer Winkpose.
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
# Revision 3 — asymmetric anatomical helmet reconstructed from all three views.
# Sections: z, transverse radius, front-most Y, rear-most Y, visor half-angle.
# The lower front chin projects forward; the rear underside rises toward the ear.
sections=[
 (1.503,.008,-.111,-.092,.04),
 (1.511,.035,-.125,-.062,.10),
 (1.524,.061,-.134,-.016,.25),
 (1.540,.077,-.140,.031,.44),
 (1.548,.083,-.143,.049,.62),
 (1.560,.090,-.145,.071,.88),
 (1.585,.097,-.146,.094,1.03),
 (1.615,.101,-.144,.108,1.08),
 (1.645,.102,-.137,.113,1.08),
 (1.675,.097,-.122,.107,1.02),
 (1.694,.087,-.104,.096,.86),
 (1.706,.081,-.089,.092,.53),
 (1.717,.073,-.074,.081,.25),
 (1.735,.052,-.045,.061,.10),
 (1.745,.031,-.022,.038,.06),
 (1.749,.014,-.005,.022,.04),
 (1.750,.0005,.008,.009,.03),
]

def section_at(z):
    # Cubic Hermite interpolation preserves smooth longitudinal curvature.
    i=next((j for j in range(len(sections)-1) if z<=sections[j+1][0]),len(sections)-2)
    z0,z1=sections[i][0],sections[i+1][0];t=(z-z0)/(z1-z0)
    values=[]
    for c in range(1,5):
        lo=max(0,i-1);hi=min(len(sections)-1,i+2)
        m0=(sections[i+1][c]-sections[lo][c])/(sections[i+1][0]-sections[lo][0])
        m1=(sections[hi][c]-sections[i][c])/(sections[hi][0]-sections[i][0])
        value=(2*t**3-3*t*t+1)*sections[i][c]+(t**3-2*t*t+t)*(z1-z0)*m0+(-2*t**3+3*t*t)*sections[i+1][c]+(t**3-t*t)*(z1-z0)*m1
        values.append(value)
    return values

def face_y(x,z):
    rx,yf,yb,alpha=section_at(z)
    return (yf+yb)/2-(yb-yf)/2*math.sqrt(max(.001,1-(x/rx)**2))

# Dense shared topology ensures the visor is part of the same convex surface.
# Exact shared seam normals are transferred to the separately editable components.
front_n=64;rear_n=96;count=front_n+rear_n
zs=sorted(set([round(sections[i][0]+(sections[i+1][0]-sections[i][0])*k/10,8) for i in range(len(sections)-1) for k in range(10)]+[sections[-1][0]]))
vertices=[]
for z in zs:
    rx,yf,yb,alpha=section_at(z)
    for j in range(count):
        theta=(-alpha+2*alpha*j/front_n) if j<=front_n else (alpha+(2*math.pi-2*alpha)*(j-front_n)/rear_n)
        contour_z=z-.008*math.exp(-((z-1.548)/.012)**2)*max(0,math.cos(theta))**4
        vertices.append((rx*math.sin(theta),(yf+yb)/2-(yb-yf)/2*math.cos(theta),contour_z))
faces=[];types=[]
for k in range(len(zs)-1):
    zmid=(zs[k]+zs[k+1])/2
    for j in range(count):
        faces.append((k*count+j,k*count+(j+1)%count,(k+1)*count+(j+1)%count,(k+1)*count+j))
        types.append('visor' if j<front_n and 1.548<=zmid<=1.706 else ('crown' if zmid>1.706 else 'shell'))
faces.extend([tuple(reversed(range(count))),tuple((len(zs)-1)*count+j for j in range(count))]);types.extend(['shell','crown'])
full=bpy.data.meshes.new('Head_Continuous_Construction');full.from_pydata(vertices,[],faces);full.update()
for polygon in full.polygons:polygon.use_smooth=True
full.update()
normals=[tuple(v.normal) for v in full.vertices]
crown=material('DB_Crown_Satin',(.075,.079,.083),.30,.15)
for kind,name,mat,col in [('shell','Head_Ceramic_Shell',white,'Head'),('crown','Head_Crown',crown,'Head'),('visor','Black_Visor',visor,'Visor')]:
    chosen=[f for f,t in zip(faces,types) if t==kind]
    ids=sorted(set(v for f in chosen for v in f));mapping={old:new for new,old in enumerate(ids)}
    obj=mesh(name,[vertices[i] for i in ids],[tuple(mapping[i] for i in f) for f in chosen],mat,col,sub=0)
    obj.data.normals_split_custom_set_from_vertices([normals[i] for i in ids])
    obj['Geometry_basis']='Shared three-view loft; front chin projects, rear underside rises'
bpy.data.meshes.remove(full)
# Recessed optical elements follow the slope of the brow instead of facing straight forward.
for x in [-.026,0,.026]:
    z=1.687;y=face_y(x,z);eps=.0001
    dx=(face_y(x+eps,z)-face_y(x-eps,z))/(2*eps)
    dz=(face_y(x,z+eps)-face_y(x,z-eps))/(2*eps)
    normal=Vector((dx,-1,dz)).normalized()
    point=Vector((x,y,z))
    for name,radius,depth,offset,mat in [('Camera_Bezel',.0053,.0008,.0004,graphite),('Camera_Lens',.0036,.0007,.00095,lens)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=radius,depth=depth,location=point+normal*offset)
        o=assign(bpy.context.object,name,mat,'Head_Elements');o.rotation_euler=normal.to_track_quat('Z','Y').to_euler()
        bevel=o.modifiers.new('Optical edge','BEVEL');bevel.width=.00025;bevel.segments=3
        o.modifiers.new('Optical normals','WEIGHTED_NORMAL')
for side in [-1,1]:
    disc('Ear_Mount',(side*.102,.037,1.639),.061,.004,graphite,'Head_Elements')
    disc('Ear_Ceramic',(side*.107,.037,1.639),.058,.008,white,'Head_Elements')
    disc('Ear_Inner_Gasket',(side*.112,.037,1.639),.048,.0025,graphite,'Head_Elements')
    disc('Ear_Center',(side*.114,.037,1.639),.040,.002,graphite,'Head_Elements')
    pts=[(side*.116,.037+.0445*math.cos(a*2*math.pi/96),1.639+.0445*math.sin(a*2*math.pi/96)) for a in range(97)]
    line('Ear_Light_Ring',pts,.00165)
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
 ('head_front',(0,-3,1.625),(0,0,1.625),.39),
 ('head_34',(.8,-1.3,1.9),(0,0,1.61),.40),
 ('head_side',(3,-.017,1.625),(0,-.017,1.625),.40),
 ('head_back',(0,3,1.625),(0,0,1.625),.39),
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
scene['Status']='Kopfrevision 3 — visuelle Freigabe ausstehend'
scene['Scale_assumption']='ca. 1,75 m; konzeptioneller Maßstab'
output=ROOT/'blender/models/danskbot_master.blend'
scene.render.filepath=str(ROOT/'renders/previews/danskbot_hero_34.png')
bpy.ops.wm.save_as_mainfile(filepath=str(output))
print('MODEL_SAVED',len(bpy.data.objects),str(output),flush=True)
if args.render:
    for name in args.views.split(','):
        pose(name=='wave')
        scene.camera=cameras[name]
        scene.render.filepath=str(ROOT/f'renders/previews/danskbot_v3_{name}.png')
        bpy.ops.render.render(write_still=True)
        if name=='wave':bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/scenes/danskbot_wave.blend'))
        print('RENDER_SAVED',name,flush=True)
    pose(False)
    scene.camera=cameras['hero_34']
    bpy.ops.wm.save_as_mainfile(filepath=str(output))
