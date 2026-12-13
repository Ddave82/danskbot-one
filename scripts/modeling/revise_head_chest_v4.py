"""Referenznahe Kopf-/Brustrevision auf Basis des archivierten V3-Masters.

Blender -b --factory-startup -P scripts/modeling/revise_head_chest_v4.py
-- --views head_34,head_front,head_side,bust --resolution 1200 --samples 48
Die Revision lädt immer V3, schreibt einen neuen Master und separate Kontrollbilder.
"""
import argparse
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
p = argparse.ArgumentParser()
p.add_argument('--views', default='head_34,head_front,head_side,bust')
p.add_argument('--resolution', type=int, default=1200)
p.add_argument('--samples', type=int, default=48)
a = p.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
bpy.ops.wm.open_mainfile(filepath=str(ROOT / 'blender/models/danskbot_master_v3.blend'))
s = bpy.context.scene


def remove(obj):
    bpy.data.objects.remove(obj, do_unlink=True)


for group in ['Head', 'Visor', 'Head_Elements']:
    for obj in list(bpy.data.collections[group].objects):
        remove(obj)
for obj in list(s.objects):
    if obj.name.startswith(('Ear_Light_Ring', 'Chest_Light', 'Back_Vent')) or obj.name in {
        'Torso_Back_Shell', 'Chest_Cover', 'Neck', 'Dannebrog', 'Flag_Horizontal', 'Flag_Vertical'
    }:
        remove(obj)


def material(name, color, roughness, metallic=0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    n = m.node_tree.nodes.get('Principled BSDF')
    n.inputs['Base Color'].default_value = (*color, 1)
    n.inputs['Roughness'].default_value = roughness
    n.inputs['Metallic'].default_value = metallic
    n.inputs['Coat Weight'].default_value = 0
    return m


white = material('DB_White_Ceramic', (.62, .59, .54), .32, .015)
dark = material('DB_Graphite', (.025, .027, .028), .43, .04)
crown = material('DB_Crown_Satin', (.032, .030, .028), .38, .015)
crown.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .20
dark.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .22
glass = material('DB_Visor_Glass', (.002, .003, .0035), .19)
glass.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .32
optical = material('DB_Optical_Glass', (.008, .07, .085), .16, .25)
bezel = material('DB_Optical_Bezel', (.025, .032, .033), .36, .15)
light = bpy.data.materials['DB_Light_Warm']
light.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 2


def objmesh(name, vertices, faces, mat, group):
    me = bpy.data.meshes.new(name + '_Mesh')
    me.from_pydata(vertices, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.data.collections[group].objects.link(ob)
    me.materials.append(mat)
    for poly in me.polygons:
        poly.use_smooth = True
    return ob


def split_surface(vertices, faces, kinds, components):
    """Shared surface normals preserve curvature across material boundaries."""
    me = bpy.data.meshes.new('Continuous_surface')
    me.from_pydata(vertices, [], faces)
    me.update()
    for poly in me.polygons:
        poly.use_smooth = True
    normals = [tuple(v.normal) for v in me.vertices]
    result = {}
    for kind, name, mat, group in components:
        chosen = [f for f, k in zip(faces, kinds) if k == kind]
        ids = sorted({i for f in chosen for i in f})
        remap = {old: new for new, old in enumerate(ids)}
        ob = objmesh(name, [vertices[i] for i in ids],
                     [tuple(remap[i] for i in f) for f in chosen], mat, group)
        ob.data.normals_split_custom_set_from_vertices([normals[i] for i in ids])
        result[kind] = ob
    bpy.data.meshes.remove(me)
    return result


def interpolate(rows, t):
    t = max(rows[0][0], min(rows[-1][0], t))
    i = next((i for i in range(len(rows)-1) if t <= rows[i+1][0]), len(rows)-2)
    x0, x1 = rows[i][0], rows[i+1][0]
    u = (t-x0)/(x1-x0)
    out = []
    for c in range(1, len(rows[0])):
        lo, hi = max(0, i-1), min(len(rows)-1, i+2)
        m0 = (rows[i+1][c]-rows[lo][c])/(rows[i+1][0]-rows[lo][0])
        m1 = (rows[hi][c]-rows[i][c])/(rows[hi][0]-rows[i][0])
        out.append((2*u**3-3*u*u+1)*rows[i][c] + (u**3-2*u*u+u)*(x1-x0)*m0
                   + (-2*u**3+3*u*u)*rows[i+1][c] + (u**3-u*u)*(x1-x0)*m1)
    return out


# Continuous helmet: a broad convex face, forward low chin and rounded crown.
# u, z, half width, front Y, back Y, visor half angle.
head_rows = [
    (0, 1.509, .008, -.091, -.079, .85),
    (.07, 1.521, .052, -.125, -.025, .95),
    (.14, 1.539, .078, -.143, .038, 1.03),
    (.20, 1.555, .092, -.153, .073, 1.10),
    (.38, 1.599, .108, -.158, .107, 1.20),
    (.57, 1.646, .111, -.149, .119, 1.23),
    (.74, 1.686, .102, -.126, .111, 1.17),
    (.80, 1.701, .093, -.111, .102, 1.10),
    (.88, 1.723, .073, -.081, .081, 1.02),
    (.95, 1.741, .043, -.042, .051, .95),
    (1, 1.750, .0004, .004, .005, .9),
]


def head_point(u, theta):
    z, width, front, back, _ = interpolate(head_rows, u)
    dome_factor = 1
    if u >= .80:
        t = (u-.80)/.20
        phi = .4+t*(math.pi/2-.4)
        dome_factor = max(.00001, math.cos(phi)/math.cos(.4))
        width = .093*dome_factor
        front, back = -.0045-.1065*dome_factor, -.0045+.1065*dome_factor
        z = 1.701+.049*(math.sin(phi)-math.sin(.4))/(1-math.sin(.4))
        dome_factor = 1-(3*t*t-2*t*t*t)
    # Brow slopes down gently at the temples instead of a horizontal cap seam.
    z -= .020 * math.sin(theta)**2 * math.exp(-((u-.80)/.15)**2)*dome_factor
    z -= .004*math.cos(theta)**2*math.exp(-((u-.20)/.07)**2)
    return Vector((width*math.sin(theta), (front+back)/2-(back-front)/2*math.cos(theta), z))


nf, nr, nz = 96, 128, 150
count = nf+nr
vertices = []
for k in range(nz+1):
    u = k/nz
    alpha = interpolate(head_rows, u)[-1]
    for j in range(count):
        th = -alpha+2*alpha*j/nf if j <= nf else alpha+(2*math.pi-2*alpha)*(j-nf)/nr
        vertices.append(tuple(head_point(u, th)))
faces, kinds = [], []
for k in range(nz):
    u = (k+.5)/nz
    for j in range(count):
        faces.append((k*count+j, k*count+(j+1)%count, (k+1)*count+(j+1)%count, (k+1)*count+j))
        kinds.append('cap' if u >= .80 else ('glass' if j < nf and u >= .20 else 'shell'))
faces.extend([tuple(reversed(range(count))), tuple(nz*count+j for j in range(count))])
kinds.extend(['shell', 'cap'])
head = split_surface(vertices, faces, kinds, [
    ('shell', 'Head_Ceramic_Shell', white, 'Head'),
    ('cap', 'Head_Crown', crown, 'Head'),
    ('glass', 'Black_Visor', glass, 'Visor'),
])


def head_normal(u, theta):
    du = head_point(u+.0001, theta)-head_point(u-.0001, theta)
    dt = head_point(u, theta+.0001)-head_point(u, theta-.0001)
    return dt.cross(du).normalized()


def curve(name, points, radius, mat, group, cyclic=False):
    data = bpy.data.curves.new(name, 'CURVE')
    data.dimensions = '3D'
    data.bevel_depth = radius
    data.bevel_resolution = 3
    sp = data.splines.new('POLY')
    sp.points.add(len(points)-1)
    for b, pos in zip(sp.points, points):
        b.co = (*pos, 1)
    sp.use_cyclic_u = cyclic
    ob = bpy.data.objects.new(name, data)
    bpy.data.collections[group].objects.link(ob)
    data.materials.append(mat)
    return ob


# A narrow curved dark sensor band integrated into the top of the visor.
sensor_band = material('DB_Sensor_Band', (.009, .011, .011), .34)
sensor_band.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.08
v, f = [], []
for i in range(13):
    u = .688 + .098*i/12
    for j in range(49):
        th = -.59+1.18*j/48
        # Rounded ends shrink the angular extent near the horizontal edges.
        th *= .87+.13*math.sin(math.pi*i/12)
        v.append(tuple(head_point(u, th)+head_normal(u, th)*.00065))
for i in range(12):
    for j in range(48):
        q=i*49+j
        f.append((q,q+1,q+50,q+49))
objmesh('Sensor_Brow_Inlay', v, f, sensor_band, 'Head_Elements')


def cylinder(name, point, radius, depth, mat, normal, group, edge=.0005):
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=radius, depth=depth, location=point)
    ob=bpy.context.object
    ob.name=name
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    bpy.data.collections[group].objects.link(ob)
    ob.rotation_euler=Vector(normal).to_track_quat('Z','Y').to_euler()
    ob.data.materials.append(mat)
    for poly in ob.data.polygons:
        poly.use_smooth=True
    mod=ob.modifiers.new('Edge radius','BEVEL');mod.width=edge;mod.segments=3
    ob.modifiers.new('Face normals','WEIGHTED_NORMAL')
    return ob


for n, th in enumerate([-.34,0,.34],1):
    u=.738
    normal=head_normal(u,th)
    pos=head_point(u,th)
    cylinder(f'Camera_Bezel_{n}',pos+normal*.0010,.0070,.0015,bezel,normal,'Head_Elements')
    cylinder(f'Camera_Lens_{n}',pos+normal*.0019,.0053,.0006,optical,normal,'Head_Elements',.0002)
    cylinder(f'Camera_Pupil_{n}',pos+normal*.0023,.0028,.0003,glass,normal,'Head_Elements',.0001)

# Side assemblies are oval in side view, conforming to the shell rather than floating.
for side in [-1,1]:
    normal=(side,0,0)
    # Sculpted cheek mount closes the gap between the curved skull and flat ear face.
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=48,location=(side*.096,.039,1.631))
    mount=bpy.context.object;mount.name='Ear_Sculpted_Mount'
    for collection in list(mount.users_collection):
        collection.objects.unlink(mount)
    bpy.data.collections['Head_Elements'].objects.link(mount)
    mount.scale=(.022,.059,.066)
    mount.data.materials.append(white)
    for polygon in mount.data.polygons:
        polygon.use_smooth=True
    for name,x,radius,depth,mat in [
        ('Ear_Gasket',.112,.0605,.003,dark),
        ('Ear_Ceramic',.116,.060,.009,white),
        ('Ear_Inner',.122,.050,.003,crown),
        ('Ear_Center',.124,.041,.002,crown),
    ]:
        ob=cylinder(name, (side*x,.039,1.631), radius, depth, mat, normal, 'Head_Elements', .0015)
        # Local cylinder Y maps to world Z.
        ob.scale.y=1.08
    pts=[(side*.125,.039+.0455*math.cos(i*2*math.pi/128),1.631+.0491*math.sin(i*2*math.pi/128)) for i in range(128)]
    curve('Ear_Light_Ring',pts,.00165,light,'Light_Accents',True)

# Neck is shorter visually and matte, with the segmented seams seen in the sheet.
neck_rows=[(1.423,.041,.039),(1.435,.044,.042),(1.46,.040,.040),(1.50,.039,.041),(1.55,.045,.047)]
v,f=[],[]
for i in range(65):
    z=1.423+(1.55-1.423)*i/64
    rx,ry=interpolate(neck_rows,z)
    for j in range(96):
        th=2*math.pi*j/96
        v.append((rx*math.sin(th),.008-ry*math.cos(th),z))
for i in range(64):
    for j in range(96):
        f.append((i*96+j,i*96+(j+1)%96,(i+1)*96+(j+1)%96,(i+1)*96+j))
objmesh('Neck',v,f,dark,'Joints')
for z in [1.453,1.479]:
    rx,ry=interpolate(neck_rows,z)
    curve('Neck_Segment_Seam',[(rx*1.005*math.sin(t*2*math.pi/128),.008-ry*1.005*math.cos(t*2*math.pi/128),z) for t in range(128)],.00065,glass,'Joints',True)

# Bulging upper chest tapers into the waist. Front lid is a separate surface,
# with an actual clearance strip exposing a recessed dark gasket underneath.
torso_rows=[
    (1.047,.084,-.076,.062),(1.07,.098,-.094,.072),
    (1.14,.116,-.113,.083),(1.23,.143,-.141,.095),
    (1.31,.162,-.154,.101),(1.36,.166,-.145,.098),
    (1.40,.145,-.113,.083),(1.43,.075,-.062,.060),
    (1.438,.051,-.048,.047),
]


def torso_point(z,theta):
    rx,yf,yb=interpolate(torso_rows,z)
    # Mild superellipse preserves a broad front but with real double curvature.
    si,co=math.sin(theta),math.cos(theta)
    x=rx*math.copysign(abs(si)**.90,si)
    y=(yf+yb)/2-(yb-yf)/2*math.copysign(abs(co)**.90,co)
    return Vector((x,y,z))


def seam_z(theta):
    return 1.318-.018*math.cos(theta)**2


nf,nr,nz=96,128,120
n=nf+nr
v,f,kinds=[],[],[]
for i in range(nz+1):
    t=i/nz
    for j in range(n):
        th=-1.24+2.48*j/nf if j<=nf else 1.24+(2*math.pi-2.48)*(j-nf)/nr
        split=seam_z(th)
        z=1.047+(split-1.047)*(t/.64) if t<=.64 else split+(1.438-split)*(t-.64)/.36
        v.append(tuple(torso_point(z,th)))
for i in range(nz):
    t=(i+.5)/nz
    for j in range(n):
        f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
        kinds.append('lid' if j<nf and t>=.64 else 'body')
parts=split_surface(v,f,kinds,[('body','Torso_Back_Shell',white,'Torso'),('lid','Chest_Service_Hatch',white,'Chest')])
lid=parts['lid']
# Shrink the panel along its surface by ~0.6 mm to reveal the gasket.
for vertex in lid.data.vertices:
    vertex.co.x *= .994
    vertex.co.z = 1.365+(vertex.co.z-1.365)*.989
lid['Function_status']='Separate service lid; hinge path and internal mechanism remain conceptual'
solid=lid.modifiers.new('Service lid wall','SOLIDIFY');solid.thickness=.002;solid.offset=-1
bottom=[torso_point(seam_z(th),th) for th in [-1.24+2.48*j/160 for j in range(161)]]
# Dense shared ring nearest the requested seam determines the exact lower edge.
seam_t=math.ceil(.64*nz-.5)/nz
bottom=[]
for j in range(161):
    th=-1.24+2.48*j/160
    split=seam_z(th)
    z=1.047+(split-1.047)*seam_t/.64 if seam_t<=.64 else split+(1.438-split)*(seam_t-.64)/.36
    pt=torso_point(z,th);pt.y-=.00025
    bottom.append(pt)
left=[torso_point(bottom[0].z+(1.438-bottom[0].z)*j/80,-1.24) for j in range(81)]
right=[torso_point(bottom[-1].z+(1.438-bottom[-1].z)*j/80,1.24) for j in range(81)]
top=[torso_point(1.438,-1.24+2.48*j/96) for j in range(97)]
curve('Service_Hatch_Shadow_Gap',bottom+right[1:]+list(reversed(top))[1:]+list(reversed(left))[1:],.00075,dark,'Chest',True)

# Flag conforms to the curved lid; no floating plaque.
red=material('DB_Dannebrog_Red',(.38,.002,.006),.40)
red.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.18
flagwhite=bpy.data.materials['DB_Dannebrog_White']
v,f=[],[]
for i in range(13):
    z=1.350+.031*i/12
    rx,yf,yb=interpolate(torso_rows,z)
    for j in range(21):
        x=-.023+.046*j/20
        theta=math.asin(math.copysign(abs(x/rx)**(1/.90),x))
        pt=torso_point(z,theta);pt.y-=.0006
        v.append(tuple(pt))
for i in range(12):
    for j in range(20):
        q=i*21+j;f.append((q,q+1,q+22,q+21))
flag=objmesh('Dannebrog',v,f,red,'Chest');flag.data.materials.append(flagwhite)
flag.parent=lid
for poly in flag.data.polygons:
    x,z=poly.center.x,poly.center.z
    poly.material_index=int(abs(x+.007)<.0024 or abs(z-1.3655)<.002)

for side in [-1,1]:
    points=[]
    for j in range(65):
        z=1.145+.112*j/64;th=side*(.77+.07*j/64)
        pt=torso_point(z,th);pt.y-=.0012
        points.append(pt)
    curve('Chest_Light',points,.0016,light,'Light_Accents')

# Keep the rear perforation detail on the reshaped shell.
for row in range(7):
    for column in range(7):
        x=(column-3)*.0058;z=1.325+row*.0056
        rx,yf,yb=interpolate(torso_rows,z)
        th=math.pi-math.asin(math.copysign(abs(x/rx)**(1/.90),x))
        pt=torso_point(z,th);pt.y+=.0003
        cylinder('Back_Vent',pt,.0013,.0007,dark,(0,1,0),'Torso',.0001)


def aim(ob,target):
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()


# Controlled studio contrast and a high/front camera comparable to the crop.
s.world.node_tree.nodes['Background'].inputs[1].default_value=.32
bpy.data.objects['Studio_Floor'].hide_render=True
for name,power,size in [('Key',220,1.7),('Fill',65,2.4),('Rim',180,1.8)]:
    ob=bpy.data.objects[name];ob.data.energy=power;ob.data.size=size*.60;ob.data.size_y=size
    aim(ob,(0,-.02,1.52))
bpy.data.objects['Key'].location=(-1.1,-1.5,2.7)
bpy.data.objects['Fill'].location=(1.5,-.3,2)
bpy.data.objects['Rim'].location=(.3,1.4,2.5)
camera_configs={
    'head_34':((.85,-1.5,1.89),(0,-.015,1.625),.36),
    'head_front':((0,-3,1.625),(0,-.015,1.625),.36),
    'head_side':((3,0,1.625),(0,-.015,1.625),.38),
    'head_back':((0,3,1.625),(0,0,1.625),.36),
    'bust':((.75,-1.7,1.79),(0,-.015,1.40),.76),
    'chest_side':((3,-.2,1.5),(0,0,1.30),.55),
}
for name,(pos,target,scale) in camera_configs.items():
    ob=bpy.data.objects.get('Camera_'+name)
    if ob is None:
        data=bpy.data.cameras.new(name);ob=bpy.data.objects.new('Camera_'+name,data)
        bpy.data.collections['Studio'].objects.link(ob)
    ob.location=pos;aim(ob,target);ob.data.type='ORTHO';ob.data.ortho_scale=scale
s.render.engine='CYCLES';s.cycles.samples=a.samples;s.cycles.use_denoising=True
s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.015
s.render.resolution_x=a.resolution;s.render.resolution_y=a.resolution;s.render.resolution_percentage=100
s.view_settings.exposure=0
s.view_settings.look='AgX - Medium High Contrast'
s['Status']='Revision 4: Kopf und gewölbte Brust mit separater Serviceklappe; visuelle Freigabe offen'
s.camera=bpy.data.objects['Camera_bust']
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/models/danskbot_master.blend'))
for view in filter(None,a.views.split(',')):
    s.camera=bpy.data.objects['Camera_'+view]
    s.render.filepath=str(ROOT/f'renders/previews/danskbot_v4_{view}.png')
    bpy.ops.render.render(write_still=True)
    print('RENDER_SAVED',view,flush=True)
s.camera=bpy.data.objects['Camera_bust']
s.render.filepath=str(ROOT/'renders/previews/danskbot_v4_bust.png')
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/models/danskbot_master.blend'))
print('REVISION_4_SAVED',flush=True)
