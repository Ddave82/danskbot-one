"""DanskBot V5: fidelity, precision shells and real panel clearances.

Always reads the immutable V4 archive. --draft renders small checks to a separate
folder; the release run writes seven V5 images and the versioned/current masters.
No internals, rig animation or explosion sequences are produced.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector, Matrix

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
import surface_geometry_v5 as geo
from surface_geometry_v5 import objmesh, material, cylinder, curve, split_surface

p = argparse.ArgumentParser()
p.add_argument('--draft', action='store_true')
p.add_argument('--views', default='head_34,head_front,head_side,bust,chest_side,front,hero_34')
p.add_argument('--resolution', type=int, default=1500)
p.add_argument('--samples', type=int, default=64)
args = p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
manifest = json.loads((ROOT/'docs/revision_5_input_hashes.json').read_text())
for path, digest in manifest.items():
    assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == digest, path
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blender/models/danskbot_master_v4.blend'))
s = bpy.context.scene
s.render.engine = 'CYCLES'


def remove(ob):
    bpy.data.objects.remove(ob, do_unlink=True)


def set_origin(ob, point):
    """Keep world geometry while providing a usable local animation pivot."""
    world = ob.matrix_world.copy()
    translation = Matrix.Translation(Vector(point))
    if ob.type == 'MESH':
        ob.data.transform(translation.inverted() @ world)
        ob.matrix_world = translation


def smoothstep(x):
    x = max(0, min(1, x))
    return x*x*(3-2*x)


class Spline:
    """Natural cubic longitudinal spline: continuous first/second derivatives."""
    def __init__(self, rows):
        self.rows = rows
        n = len(rows)
        self.second = []
        for c in range(1, len(rows[0])):
            y2, u = [0.0]*n, [0.0]*n
            for i in range(1,n-1):
                h0=rows[i][0]-rows[i-1][0];h1=rows[i+1][0]-rows[i][0]
                sig=h0/(h0+h1);den=sig*y2[i-1]+2
                y2[i]=(sig-1)/den
                slope=(rows[i+1][c]-rows[i][c])/h1-(rows[i][c]-rows[i-1][c])/h0
                u[i]=(6*slope/(h0+h1)-sig*u[i-1])/den
            for i in range(n-2,-1,-1): y2[i]=y2[i]*y2[i+1]+u[i]
            self.second.append(y2)

    def __call__(self,t):
        r=self.rows;t=max(r[0][0],min(r[-1][0],t))
        i=next((i for i in range(len(r)-1) if t<=r[i+1][0]),len(r)-2)
        h=r[i+1][0]-r[i][0];a=(r[i+1][0]-t)/h;b=1-a
        return [a*r[i][c+1]+b*r[i+1][c+1]+((a**3-a)*d[i]+(b**3-b)*d[i+1])*h*h/6 for c,d in enumerate(self.second)]


white=material('DB_White_Ceramic',(.59,.565,.525),.34,0)
dark=material('DB_Graphite',(.017,.020,.022),.40,.04)
crown=material('DB_Crown_Satin',(.035,.034,.031),.32,.03)
visor=material('DB_Visor_Glass',(.0015,.002,.0023),.135,0)
metal=material('DB_Brushed_Metal',(.13,.145,.15),.32,.65)
optical=material('DB_Optical_Glass',(.002,.017,.022),.19,.04)
bezel=material('DB_Optical_Bezel',(.012,.016,.017),.32,.08)
for mat in [white,dark,crown,visor,optical,bezel]:
    node=mat.node_tree.nodes['Principled BSDF']
    node.inputs['Specular IOR Level'].default_value=.27
    node.inputs['IOR'].default_value=1.46
    node.inputs['Coat Weight'].default_value=0
light=material('DB_Light_Warm',(1,.72,.43),.35)
light.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.72,.43,1)
light.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1.3

# The common surface, rather than three independently rounded primitives, carries
# the head silhouette. Move the lower visor corners upwards on the same surface.
for group in ['Head','Visor','Head_Elements']:
    for ob in list(bpy.data.collections[group].objects): remove(ob)
for ob in list(s.objects):
    if ob.name.startswith(('Ear_Light_Ring','Neck_Segment_Seam')): remove(ob)


def head_point(u,theta):
    lift=.10*(abs(math.sin(theta))/math.sin(1.10))**4*math.exp(-((u-.20)/.10)**2)
    pt=geo.head_point(min(1,u+lift),theta)
    pt.x*=.975
    pt.z-=.012+.010*smoothstep((pt.z-1.68)/.07)
    return pt


def head_normal(u,theta):
    du=head_point(min(.99999,u+.00005),theta)-head_point(max(0,u-.00005),theta)
    dt=head_point(u,theta+.00005)-head_point(u,theta-.00005)
    return dt.cross(du).normalized()


nf,nr,nz=96,128,150
n=nf+nr;v,f,kinds=[],[],[]
for i in range(nz+1):
    u=i/nz;alpha=geo.interpolate(geo.head_rows,u)[-1]
    for j in range(n):
        th=-alpha+2*alpha*j/nf if j<=nf else alpha+(2*math.pi-2*alpha)*(j-nf)/nr
        v.append(tuple(head_point(u,th)))
for i in range(nz):
    for j in range(n):
        f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
        kinds.append('cap' if (i+.5)/nz>=.80 else ('visor' if j<nf and (i+.5)/nz>=.20 else 'shell'))
f.extend([tuple(reversed(range(n))),tuple(nz*n+j for j in range(n))]);kinds+=['shell','cap']
split_surface(v,f,kinds,[('cap','Head_Crown',crown,'Head'),('visor','Black_Visor',visor,'Visor'),('shell','Head_Ceramic_Shell',white,'Head')])

# The band is 0.15 mm above the visor and the lenses only project 0.6 mm.
band=material('DB_Sensor_Band',(.003,.004,.0045),.22)
band.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.22
v,f=[],[]
for i in range(17):
    t=i/16;u=.706+.074*t
    half=.40+.095*math.sqrt(max(0,1-(2*t-1)**2))
    for j in range(65):
        th=half*(2*j/64-1)
        v.append(tuple(head_point(u,th)+head_normal(u,th)*.00015))
for i in range(16):
    for j in range(64):
        q=i*65+j;f.append((q,q+1,q+66,q+65))
objmesh('Sensor_Brow_Inlay',v,f,band,'Head_Elements')
for idx,th in enumerate([-.285,0,.285],1):
    u=.744;normal=head_normal(u,th);pt=head_point(u,th)
    for name,radius,depth,offset,mat in [('Bezel',.0048,.0006,.00025,bezel),('Lens',.0035,.00035,.00050,optical),('Pupil',.0018,.00015,.00072,visor)]:
        cylinder(f'Camera_{name}_{idx}',pt+normal*offset,radius,depth,mat,normal,'Head_Elements',.00012)


def skull_x(y,z):
    """Find the actual right-side head surface for an attached curved ear flange."""
    u,th=.55,1.95
    for _ in range(18):
        pt=head_point(u,th)
        du=(head_point(u+.0001,th)-head_point(u-.0001,th))/.0002
        dt=(head_point(u,th+.0001)-head_point(u,th-.0001))/.0002
        det=du.y*dt.z-dt.y*du.z
        if abs(det)<1e-10: break
        ey,ez=y-pt.y,z-pt.z
        u=max(.15,min(.87,u+(ey*dt.z-dt.y*ez)/det))
        th=max(.55,min(2.7,th+(du.y*ez-ey*du.z)/det))
    return head_point(u,th).x


for side in [-1,1]:
    cy,cz=.037,1.620
    v,f=[],[]
    for i in range(13):
        t=i/12;radius=.0475+.0105*t
        for j in range(128):
            th=2*math.pi*j/128;y=cy+radius*math.cos(th);z=cz+radius*math.sin(th)
            base=skull_x(y,z)+.0002
            x=.113+(base-.113)*smoothstep(t)
            v.append((side*x,y,z))
    for i in range(12):
        for j in range(128):
            face=(i*128+j,i*128+(j+1)%128,(i+1)*128+(j+1)%128,(i+1)*128+j)
            f.append(face if side==-1 else tuple(reversed(face)))
    mount=objmesh('Ear_Conformal_Flange_'+str(side),v,f,white,'Head_Elements')
    for name,x,radius,depth,mat in [('Ceramic',.113,.050,.004,white),('Inner',.1155,.043,.0015,crown),('Center',.1165,.0355,.0015,crown)]:
        cylinder('Ear_'+name+'_'+str(side),(side*x,cy,cz),radius,depth,mat,(side,0,0),'Head_Elements',.0008)
    curve('Ear_Light_Ring_'+str(side),[(side*.1175,cy+.039*math.cos(j*math.tau/128),cz+.039*math.sin(j*math.tau/128)) for j in range(128)],.00115,light,'Light_Accents',True)

# Shorten the neck's visible upper section together with the head, not the body.
neck=bpy.data.objects['Neck']
for vert in neck.data.vertices:
    vert.co.z-=.012*smoothstep((vert.co.z-1.43)/.09)
for z in [1.453,1.477]:
    curve('Neck_Segment_Seam',[(.040*math.sin(j*math.tau/128),.008-.040*math.cos(j*math.tau/128),z) for j in range(128)],.0003,dark,'Joints',True)

def precision_loft(name, rows, mat, group, pivot, angular=96, longitudinal=64, q=.025):
    """C2 outer surface with sampled tangent fillets and planar radial caps.

    No subdivision of large n-gons: the original cause of the pleated highlights.
    Rows: z, center X/Y, half width/depth. All visible side faces are quads.
    """
    fn=Spline(rows);z0,z1=rows[0][0],rows[-1][0]
    edge=min(.003,(z1-z0)*.075,min(rows[0][-2:]+rows[-1][-2:])*.22)
    rings=[]
    for factor in [.0001,.25,.50,.75,1]:
        x,y,rx,ry=fn(z0);rings.append((z0,x,y,(rx-edge)*factor,(ry-edge)*factor))
    for i in range(1,9):
        t=math.pi*i/16;z=z0+edge*(1-math.cos(t));x,y,rx,ry=fn(z)
        rings.append((z,x,y,rx-edge+edge*math.sin(t),ry-edge+edge*math.sin(t)))
    for i in range(1,longitudinal):
        z=z0+edge+(z1-z0-2*edge)*i/longitudinal
        rings.append((z,*fn(z)))
    for i in range(9):
        t=math.pi*i/16;z=z1-edge+edge*math.sin(t);x,y,rx,ry=fn(z)
        rings.append((z,x,y,rx-edge+edge*math.cos(t),ry-edge+edge*math.cos(t)))
    for factor in [.75,.5,.25,.0001]:
        x,y,rx,ry=fn(z1);rings.append((z1,x,y,(rx-edge)*factor,(ry-edge)*factor))
    v,f=[],[]
    for z,x,y,rx,ry in rings:
        for j in range(angular):
            th=j*math.tau/angular
            v.append((x+rx*(math.sin(th)+q*math.sin(3*th))/(1-q),
                      y-ry*(math.cos(th)-q*math.cos(3*th))/(1-q),z))
    for i in range(len(rings)-1):
        for j in range(angular):
            f.append((i*angular+j,i*angular+(j+1)%angular,(i+1)*angular+(j+1)%angular,(i+1)*angular+j))
    v.extend([(rows[0][1],rows[0][2],z0),(rows[-1][1],rows[-1][2],z1)])
    for j in range(angular):
        f.append((len(v)-2,(j+1)%angular,j))
        k=(len(rings)-1)*angular
        f.append((len(v)-1,k+j,k+(j+1)%angular))
    ob=objmesh(name,v,f,mat,group)
    ob['Surface_method']='C2 profile loft / tangent fillets / planar radial caps; no n-gon subdivision'
    set_origin(ob,pivot)
    return ob


resurfaced=[]
for ob in list(s.objects):
    if ob.type!='MESH' or not any(m.type=='SUBSURF' for m in ob.modifiers): continue
    if ob.name.startswith('Shoulder_Cap'): continue
    count=len(ob.data.polygons[0].vertices)
    if count<8 or len(ob.data.vertices)%count: continue
    coords=[ob.matrix_world@vert.co for vert in ob.data.vertices]
    rows=[]
    for i in range(0,len(coords),count):
        ring=coords[i:i+count]
        cx=sum(p.x for p in ring)/count;cy=sum(p.y for p in ring)/count
        rows.append((sum(p.z for p in ring)/count,cx,cy,max(abs(p.x-cx) for p in ring),max(abs(p.y-cy) for p in ring)))
    if any(rows[i+1][0]<=rows[i][0]+1e-8 for i in range(len(rows)-1)): continue
    name=ob.name;mat=ob.data.materials[0];group=ob.users_collection[0].name;pivot=ob.location.copy()
    small='Finger' in name or 'Thumb' in name
    # Preserve established silhouettes; only the arm envelopes receive a tighter taper.
    if name.startswith('Upper_Arm'):
        side=-1 if name.endswith('_L') else 1
        rows=[(1.12,side*.237,0,.029,.034),(1.14,side*.235,0,.033,.039),
              (1.23,side*.219,0,.036,.043),(1.302,side*.207,0,.035,.044)]
    if name.startswith('Forearm'):
        rows=[(z,x,y,rx*.98,ry*.98) for z,x,y,rx,ry in rows]
    if name=='Pelvis_Frame':
        # Keep the re-surfaced inner frame behind the unchanged white pelvis panels.
        rows=[(z,x,y,rx,ry*.86) for z,x,y,rx,ry in rows]
    remove(ob)
    precision_loft(name,rows,mat,group,pivot,32 if small else 96,24 if small else 72,.065 if name.startswith('Foot') else .018)
    resurfaced.append(name)


# A shaped shoulder shield, with a separate side face, replaces the old domed cap.
def shoulder_point(r,theta,side):
    sn=math.sin(theta);cs=math.cos(theta)
    yedge=-.068*cs*(1-.12*max(0,-sn))
    zedge=1.349+(.067 if sn>=0 else .058)*sn
    xedge=.156+.060*max(0,-sn)**1.2+.006*max(0,cs)
    x=.239+(xedge-.239)*r**3
    return Vector((side*x,r*yedge,1.349+r*(zedge-1.349)))


for side,suffix in [(-1,'L'),(1,'R')]:
    remove(bpy.data.objects['Shoulder_Cap_'+suffix])
    joint=bpy.data.objects['Shoulder_Joint_'+suffix]
    joint.scale.x*=.78;joint.scale.y*=.66;joint.scale.z*=.80
    # Separate fields, 0.4 mm actual clearance between side panel and wrapping rim.
    for name,r0,r1 in [('Shoulder_Cap_',.0001,.735),('Shoulder_Rim_',.740,1.0)]:
        v,f=[],[]
        for i in range(33):
            r=r0+(r1-r0)*i/32
            for j in range(128): v.append(tuple(shoulder_point(r,math.tau*j/128,side)))
        for i in range(32):
            for j in range(128):
                face=(i*128+j,i*128+(j+1)%128,(i+1)*128+(j+1)%128,(i+1)*128+j)
                f.append(face if side>0 else tuple(reversed(face)))
        ob=objmesh(name+suffix,v,f,white,'Arms')
        solid=ob.modifiers.new('Shell wall 1.8 mm','SOLIDIFY');solid.thickness=.0018;solid.offset=-1
        bevel_mod=ob.modifiers.new('Controlled rim radius','BEVEL');bevel_mod.width=.00065;bevel_mod.segments=3;bevel_mod.limit_method='ANGLE'
        set_origin(ob,(side*.181,0,1.357))
        ob['Surface_method']='Curved shield patch with wrapped rim, physically separated side panel'

# Gently reduce the V4 chest peak while preserving its characteristic convexity.
torso_rows=[list(r) for r in geo.torso_rows]
for row in torso_rows:
    row[2]+=.007*math.exp(-((row[0]-1.31)/.09)**2)
torso_spline=Spline(torso_rows)


def torso_point(z,theta):
    rx,yf,yb=torso_spline(z);q=.018
    return Vector((rx*(math.sin(theta)+q*math.sin(3*theta))/(1-q),
                   (yf+yb)/2-(yb-yf)/2*(math.cos(theta)-q*math.cos(3*theta))/(1-q),z))


def torso_normal(z,theta):
    dz=torso_point(min(1.438,z+.00002),theta)-torso_point(max(1.047,z-.00002),theta)
    dt=torso_point(z,theta+.00002)-torso_point(z,theta-.00002)
    return dt.cross(dz).normalized()


def cut_z(theta): return 1.318-.018*math.cos(theta)**2


for ob in list(s.objects):
    if ob.name in {'Torso_Back_Shell','Chest_Service_Hatch','Dannebrog','Service_Hatch_Shadow_Gap'} or ob.name.startswith(('Chest_Light','Back_Vent','Back_Light')):
        remove(ob)


def torso_patch(name,ang0,ang1,zlo,zhi,group,mat,wall=False):
    v,f,normals=[],[],[]
    for i in range(81):
        t=i/80
        for j in range(129):
            th=ang0+(ang1-ang0)*j/128;z=zlo(th)+(zhi(th)-zlo(th))*t
            v.append(tuple(torso_point(z,th)));normals.append(tuple(torso_normal(z,th)))
    for i in range(80):
        for j in range(128):
            k=i*129+j;f.append((k,k+1,k+130,k+129))
    ob=objmesh(name,v,f,mat,group);ob.data.normals_split_custom_set_from_vertices(normals)
    if wall:
        mod=ob.modifiers.new('Inward wall 2 mm','SOLIDIFY');mod.thickness=.002;mod.offset=-1
        mod=ob.modifiers.new('Panel edge radius 0.2 mm','BEVEL');mod.width=.0002;mod.segments=3;mod.limit_method='ANGLE'
    return ob


gap=.0007
torso_patch('Torso_Front_Lower',-1.24,1.24,lambda th:1.047,lambda th:cut_z(th)-gap/2,'Torso',white,True)
torso_patch('Torso_Back_Shell',1.24,math.tau-1.24,lambda th:1.047,lambda th:1.438,'Torso',white,True)
lid=torso_patch('Chest_Service_Hatch',-1.2365,1.2365,lambda th:cut_z(th)+gap/2,lambda th:1.43765,'Chest',white,True)
lid['Gap_target_m']=gap;lid['Wall_thickness_m']=.002
lid['Function_status']='Exterior panel only; hinge and opening mechanism not engineered'

# A recessed backing strip lies behind the open gap; no black tube on the surface.
boundary=[(cut_z(th),th) for th in [-1.24+2.48*j/160 for j in range(161)]]
boundary += [(cut_z(1.24)+(1.438-cut_z(1.24))*j/80,1.24) for j in range(1,81)]
boundary += [(1.438,1.24-2.48*j/160) for j in range(1,161)]
boundary += [(1.438-(1.438-cut_z(-1.24))*j/80,-1.24) for j in range(1,80)]
pts=[torso_point(z,th)-torso_normal(z,th)*.0015 for z,th in boundary]
v,f=[],[]
for i,(z,th) in enumerate(boundary):
    tangent=(pts[(i+1)%len(pts)]-pts[i-1]).normalized()
    sideways=tangent.cross(torso_normal(z,th)).normalized()
    v.extend([tuple(pts[i]-sideways*.0016),tuple(pts[i]+sideways*.0016)])
for i in range(len(pts)):
    j=(i+1)%len(pts);f.append((2*i,2*j,2*j+1,2*i+1))
objmesh('Service_Hatch_Recess',v,f,dark,'Torso')

# Curved paint decal. Exact cross boundaries avoid stair-stepped material assignment.
red=material('DB_Dannebrog_Red',(.50,.0035,.018),.46)
red.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.06
flagwhite=material('DB_Dannebrog_White',(.75,.74,.71),.44)
us=sorted(set([j/40 for j in range(41)]+[.28,.38]))
vs=sorted(set([j/28 for j in range(29)]+[.44,.56]))
v,f=[],[]
for t in vs:
    z=1.350+.031*t
    for u in us:
        x=-.023+.046*u
        lo,hi=-.4,.4
        for _ in range(24):
            th=(lo+hi)/2
            if torso_point(z,th).x<x: lo=th
            else: hi=th
        th=(lo+hi)/2
        v.append(tuple(torso_point(z,th)+torso_normal(z,th)*.00018))
for i in range(len(vs)-1):
    for j in range(len(us)-1):
        k=i*len(us)+j;f.append((k,k+1,k+1+len(us),k+len(us)))
flag=objmesh('Dannebrog',v,f,red,'Chest');flag.data.materials.append(flagwhite)
for i in range(len(vs)-1):
    for j in range(len(us)-1):
        u=(us[j]+us[j+1])/2;t=(vs[i]+vs[i+1])/2
        flag.data.polygons[i*(len(us)-1)+j].material_index=int(.28<u<.38 or .44<t<.56)
flag.parent=lid

# Narrow light ribbons follow the actual curved housing with almost flush lenses.
for side in [-1,1]:
    v,f=[],[]
    for i in range(97):
        t=i/96;z=1.145+.119*t;center=side*(.76+.12*smoothstep(t))
        for delta in [-.009,.009]:
            th=center+delta
            v.append(tuple(torso_point(z,th)+torso_normal(z,th)*.00025))
    for i in range(96): f.append((2*i,2*i+1,2*i+3,2*i+2))
    objmesh('Chest_Light_'+str(side),v,f,light,'Light_Accents')
for row in range(7):
    for col in range(7):
        x=(col-3)*.0058;z=1.325+row*.0056;rx=torso_spline(z)[0]
        th=math.pi-math.asin(x/rx);pt=torso_point(z,th)
        cylinder('Back_Vent',pt+torso_normal(z,th)*.0002,.0013,.0005,dark,torso_normal(z,th),'Torso',.0001)
curve('Back_Light',[tuple(torso_point(1.115,math.pi-.45+.9*j/64)+torso_normal(1.115,math.pi-.45+.9*j/64)*.0003) for j in range(65)],.0012,light,'Light_Accents')

def aim(ob,target):
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()

# Reuse the light studio; make background brightness independent of illumination.
world=bpy.data.worlds.new('V5_White_Studio');world.use_nodes=True;s.world=world
nt=world.node_tree;nt.nodes.clear()
ambient=nt.nodes.new('ShaderNodeBackground');ambient.inputs[0].default_value=(.8,.85,1,1);ambient.inputs[1].default_value=.24
background=nt.nodes.new('ShaderNodeBackground');background.inputs[0].default_value=(1,1,1,1);background.inputs[1].default_value=3
ray=nt.nodes.new('ShaderNodeLightPath');mix=nt.nodes.new('ShaderNodeMixShader');out=nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(ray.outputs['Is Camera Ray'],mix.inputs[0]);nt.links.new(ambient.outputs[0],mix.inputs[1]);nt.links.new(background.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],out.inputs[0])
floor=bpy.data.objects['Studio_Floor'];floor.hide_render=False
floor.location.z=.011
for name,pos,power,width,height in [('Key',(-1.7,-2.5,3.0),180,1.5,2.5),('Fill',(2,-1,2),65,1.6,2.5),('Rim',(1,1.8,2.7),180,1.2,2.2)]:
    ob=bpy.data.objects[name];ob.location=pos;ob.data.energy=power;ob.data.size=width;ob.data.size_y=height;aim(ob,(0,0,1.0))
data=bpy.data.lights.new('Studio_Background_Wash','AREA');data.energy=1300;data.shape='DISK';data.size=5
wash=bpy.data.objects.new('Studio_Background_Wash',data);bpy.data.collections['Studio'].objects.link(wash)
wash.location=(0,2.5,3.5);aim(wash,(0,2,0))
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=0
configs={
 'head_34':((.85,-1.5,1.86),(0,-.015,1.608),.36),
 'head_front':((0,-3,1.608),(0,-.015,1.608),.36),
 'head_side':((3,0,1.608),(0,-.015,1.608),.38),
 'bust':((.75,-1.7,1.77),(0,-.015,1.39),.77),
 'chest_side':((3,-.2,1.5),(0,0,1.30),.55),
 'front':((0,-6,.88),(0,0,.88),1.98),
 'hero_34':((2.7,-4.5,1.95),(0,0,.87),1.98),
}
for name,(pos,target,scale) in configs.items():
    ob=bpy.data.objects['Camera_'+name];ob.location=pos;aim(ob,target);ob.data.ortho_scale=scale
s.cycles.device='CPU';s.cycles.samples=24 if args.draft else args.samples
s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.02 if args.draft else .012
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8' if args.draft else '16'
s['Status']='Revision 5 — Kontrollstand zur visuellen Abnahme, keine vollständige Designfreigabe'
s['Resurfaced_components']=json.dumps(resurfaced)
folder=ROOT/('renders/previews/v5_draft' if args.draft else 'renders/previews')
folder.mkdir(parents=True,exist_ok=True)
def configure_view(view):
    s.camera=bpy.data.objects['Camera_'+view]
    size=750 if args.draft else args.resolution
    s.render.resolution_x=int(size*.75) if view in {'front','hero_34'} else size
    s.render.resolution_y=size;s.render.resolution_percentage=100
    s.render.filepath=str(folder/f'danskbot_v5_{view}.png')
    floor.hide_render=view not in {'front','hero_34'}
configure_view('hero_34')
if not args.draft:
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/models/danskbot_master_v5.blend'))
for view in filter(None,args.views.split(',')):
    configure_view(view);bpy.ops.render.render(write_still=True)
    print('V5_RENDER_SAVED',view,flush=True)
configure_view('hero_34')
if not args.draft:
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/models/danskbot_master_v5.blend'))
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/models/danskbot_master.blend'))
print('V5_COMPLETE',len(resurfaced),flush=True)
