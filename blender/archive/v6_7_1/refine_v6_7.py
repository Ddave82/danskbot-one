"""V6.7. Rebuild the contact surfaces as a common loft in the V6.6 studio."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix
from math import sin, cos, pi, tau

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
import surface_geometry_v5 as geo

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

base = ROOT/'blender/scenes/danskbot_studio_v6_6.blend'
master = ROOT/'blender/models/danskbot_master_v6_6.blend'
record = json.loads((ROOT/'renders/previews/v6_6/danskbot_v6_6_portrait.json').read_text())
assert digest(base) == record['studio'] and digest(master) == record['master']
bpy.ops.wm.open_mainfile(filepath=str(base))
s = bpy.context.scene
objects = bpy.data.objects
materials = bpy.data.materials
white = materials['V6_Warm_Shell']
graphite = materials['V6_1_Satin_Graphite']
trim = materials['V66_Satin_Reveal']
pearl = materials['V6_4_Soft_Graphite_Pearl']
light = materials['DB_Light_Warm']

def remove(name):
    if name in objects:
        objects.remove(objects[name], do_unlink=True)

def parent(ob, anchor):
    if anchor:
        ob.parent = anchor
        ob.matrix_parent_inverse = anchor.matrix_world.inverted()
    return ob

def solid(name, verts, faces, mat, group, anchor, outer=0):
    remove(name)
    ob = geo.objmesh(name, verts, faces, mat, group)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    assert all(e.is_contiguous and e.is_manifold for e in bm.edges), name
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    if outer:
        for poly in ob.data.polygons:
            poly.use_smooth = poly.index < 2*outer
    return parent(ob, anchor)

def skin(name, verts, faces, mat, group, anchor, center, wall=.0015):
    # Radial inner wall. No offset along a folded seam or automatic corner mitre.
    n = len(verts)
    if name.startswith('Patella_'):
        inner = [p+Vector((0,wall,0)) for p in verts]
    else:
        inner = [p - (p-center).normalized()*wall for p in verts]
    edges = set()
    for f in faces:
        for a,b in zip(f, f[1:]+f[:1]):
            if (b,a) in edges:
                edges.remove((b,a))
            else:
                edges.add((a,b))
    inside = [tuple(n+i for i in reversed(f)) for f in faces]
    sides = [(a,a+n,b+n,b) for a,b in sorted(edges)]
    ob = solid(name,verts+inner,faces+inside+sides,mat,group,anchor,len(faces))
    ob['wall_m'] = wall
    return ob

def spline(rows, u):
    # Uniform cubic B-spline, C2 across all knots, reflected endpoint controls.
    i = max(0, min(len(rows)-2, int(u)))
    t = u-i
    w = ((1-t)**3, 4-6*t*t+3*t**3, 1+3*t+3*t*t-3*t**3, t**3)
    a,b = rows[i], rows[i+1]
    controls = (rows[i-1] if i else tuple(2*x-y for x,y in zip(a,b)), a,b,
                rows[i+2] if i+2<len(rows) else tuple(2*y-x for x,y in zip(a,b)))
    return tuple(sum(x*y for x,y in zip(w,col))/6 for col in zip(*controls))

# Radius, front, rear and three elevations in mm, from chin to pole.
# The opening above the unchanged neck is set back relative to the chin.
profile = [
    (.45,-94.5,-93.5,1497.5,1497.5,1497.5),
    (40,-123,-35,1498.0,1500,1508),
    (69,-140,34,1515,1515,1523),
    (91,-154,80,1540,1543,1540),
    (103,-159,106,1564,1567,1567),
    (109,-160,119,1591,1594,1594),
    (111,-155,124,1622,1624,1624),
    (109,-143,120,1652,1654,1654),
    (98,-124,109,1683,1686,1686),
    (76,-89,83,1709,1709,1709),
    (43,-45,49,1726,1726,1726),
    (.3,2.7,3.3,1732,1732,1732)]
center = Vector((0,-.013,1.617))
def surface(u,a):
    r,yf,yb,zf,zs,zb = spline(profile,u)
    # Zero slope at the crown pole, independent of the last control chord.
    if u>10:
        zs = zf = zb = zs+6*(u-10)**3*(11-u)
    c = cos(a)
    z = zs + (zf-zs if c>0 else zb-zs)*c*c
    return Vector((r*sin(a),(yf+yb-(yb-yf)*c)/2,z))*.001

def normal(u,a):
    return (surface(u,a+.001)-surface(u,a-.001)).cross(
            surface(u+.001,a)-surface(u-.001,a)).normalized()

def brow(a):
    # Single uninterrupted arc across the sensor glass and around the ears.
    return 7.99 - 1.12*sin(a)**2 - .23*(1-cos(a))

def head():
    tilt = objects['V6_4_Head_Tilt_Anchor']
    cover = objects['Head_Cover_Lift_Anchor']
    # The lower visor edge has a vertical tangent where it joins the side.
    nf,nr = 144,180
    n = nf+nr
    limit = 1.405
    columns = []
    for j in range(n):
        if j<=nf:
            t = (2*j/nf-1)*pi/2
            a = limit*(.96*sin(t)+.04*t*2/pi)
            bottom = 2.98 + 1.96*(1-cos(t))**1.42
        else:
            t = (j-nf)/nr
            a = limit+(tau-2*limit)*t
            bottom = 4.94-.80*sin(pi*t)**2
        columns.append((a,bottom,brow(a)))
    vs,fs,kinds = [],[],[]
    low,mid,high = 76,84,78
    for i in range(low+mid+high+1):
        for j,(a,b,c) in enumerate(columns):
            if i<=low:
                u = b*i/low
            elif i<=low+mid:
                u = b+(c-b)*(i-low)/mid
            else:
                u = c+(11-c)*(i-low-mid)/high
            # Sweep towards the temple before the glass meets the crown.
            x = max(0, min(1, (i-low)/mid))
            x = x**5
            bend = .115*x*sin(a)/sin(limit)
            a -= bend
            u += (brow(a)-c)*(x if i<=low+mid else (11-u)/(11-c))
            p = surface(u,a)
            # Fine recessed parting line, backed by the radial wall.
            if i==low+mid or (i==low and j<=nf) or (low<i<low+mid and j in (0,nf)):
                p -= .000115*normal(u,a)
            vs.append(p)
            if i:
                k = (i-1)*n+j
                m = (i-1)*n+(j+1)%n
                fs.append((k,m,m+n,k+n))
                kinds.append('cap' if i>low+mid else ('glass' if i>low and j<nf else 'white'))
    fs += [tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))]
    kinds += ['white','cap']
    for key,name,mat,group,anchor in [
        ('glass','Black_Visor',materials['DB_Visor_Glass'],'Visor',tilt),
        ('white','Head_Ceramic_Shell',materials['DB_White_Ceramic'],'Head',tilt),
        ('cap','Head_Crown',pearl,'Head',cover)]:
        ff = [f for f,k in zip(fs,kinds) if k==key]
        ids = sorted(set(x for f in ff for x in f))
        lut = {v:i for i,v in enumerate(ids)}
        ob = skin(name,[vs[j] for j in ids],[tuple(lut[j] for j in f) for f in ff],
                  mat,group,anchor,center)
        if key=='cap':
            ob.data.transform(Matrix.Translation(-cover.matrix_world.translation))
            ob.location = cover.matrix_world.translation
            ob['planned_opening'] = 'Separate cover, lift study only'
    # The inlay follows the same curvature as the visor, with rounded ends.
    def band_u(a):
        return brow(a)-.427+.098*sin(a)**2
    pts,fs = [],[]
    for i in range(41):
        t = -1+2*i/40
        width = .456 + .114*math.sqrt(max(0,1-t*t))
        for j in range(113):
            a = width*(2*j/112-1)
            u = band_u(a)+t*.379
            pts.append(surface(u,a)+normal(u,a)*.00018)
            if i and j:
                k = i*113+j
                fs.append((k-114,k-113,k,k-1))
    skin('Sensor_Brow_Inlay',pts,fs,materials['DB_Sensor_Band'],'Head_Elements',tilt,center,.00024)
    for i,a in enumerate((-.31,0,.31),1):
        u = band_u(a)
        p,no = surface(u,a),normal(u,a)
        for part,r,h,depth,mat in [('Bezel',.0067,.00035,.00068,materials['DB_Optical_Bezel']),
                                  ('Lens',.00485,.00064,.00034,materials['DB_Optical_Glass']),
                                  ('Pupil',.00247,.00081,.00020,materials['DB_Visor_Glass'])]:
            name = f'Camera_{part}_{i}'
            remove(name)
            parent(geo.cylinder(name,p+no*h,r,depth,mat,no,'Head_Elements',.000085),tilt)
        # A convex sapphire cover and a narrow iris rim break up the flat disks.
        tangent=no.cross(Vector((0,0,1))).normalized()
        up=tangent.cross(no).normalized()
        parent(geo.curve('V67_Iris_'+str(i), [p+no*.000875+.00338*(tangent*cos(k*tau/72)+up*sin(k*tau/72))
                    for k in range(72)],.00018,trim,'Head_Elements',True),tilt)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,location=p+no*.00093)
        lens=bpy.context.object
        lens.name='V67_Optic_'+str(i)
        for col in list(lens.users_collection):
            col.objects.unlink(lens)
        bpy.data.collections['Head_Elements'].objects.link(lens)
        lens.rotation_euler=no.to_track_quat('Z','Y').to_euler()
        lens.scale=(.00235,.00235,.00068)
        lens.data.materials.append(materials['DB_Optical_Glass'])
        for poly in lens.data.polygons: poly.use_smooth=True
        parent(lens,tilt)
    fit_ears(tilt)

def fit_ears(tilt):
    cy,cz = .030,1.613
    # Invert the loft in the side projection at every outer flange sample.
    def at(y,z):
        u0,u1 = 2.,9.
        for _ in range(16):
            u=(u0+u1)/2
            _,yf,yb,*_ = spline(profile,u)
            a=math.acos(max(-1,min(1,(yf+yb-2000*y)/(yb-yf))))
            p=surface(u,a)
            if p.z<z: u0=u
            else: u1=u
        return p.x
    for sign in (-1,1):
        name='Ear_Conformal_Flange_'+str(sign)
        remove(name)
        pts,faces=[],[]
        for i in range(17):
            t=i/16
            radius=.049+.014*t
            for j in range(144):
                a=tau*j/144
                y,z=cy+radius*cos(a),cz+radius*sin(a)
                x=.113+(at(y,z)-.00025-.113)*t*t*(3-2*t)
                pts.append((sign*x,y,z))
                if i:
                    k=(i-1)*144+j
                    q=(i-1)*144+(j+1)%144
                    f=(k,q,q+144,k+144)
                    faces.append(f if sign<0 else f[::-1])
        ob=parent(geo.objmesh(name,pts,faces,white,'Head_Elements'),tilt)
        mod=ob.modifiers.new('Flange lining','SOLIDIFY')
        mod.thickness=.0008
        for key,x,r,d,mat in [('Ceramic',.1128,.051,.005,white),
                              ('Inner',.1155,.045,.002,trim),
                              ('Center',.1166,.0355,.0018,materials['DB_Crown_Satin'])]:
            name='Ear_'+key+'_'+str(sign)
            remove(name)
            parent(geo.cylinder(name,(sign*x,cy,cz),r,d,mat,(sign,0,0),'Head_Elements',.00085),tilt)
        name='Ear_Light_Ring_'+str(sign)
        remove(name)
        parent(geo.curve(name,[(sign*.1168,cy+.039*cos(j*tau/192),cz+.039*sin(j*tau/192))
                               for j in range(192)],.00172,light,'Light_Accents',True),tilt)

def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()

def loft(name, rows, side, suffix, mat, group, anchor, count=64, steps=6):
    # Longitudinal C2 guide curves. Extra sections roll the lip into the end face.
    pts,faces=[],[]
    levels=(len(rows)-1)*steps
    for i in range(levels+1):
        z,x,y,r,f,b = spline(rows,i/steps)
        for j in range(count):
            a=tau*j/count
            c=cos(a)
            pts.append(Vector((side*x+r*sin(a), y-(f if c>=0 else b)*c, z))*.001)
            if i:
                k=(i-1)*count+j
                q=(i-1)*count+(j+1)%count
                faces.append((k,q,q+count,k+count))
    faces.extend([tuple(reversed(range(count))),tuple(range(len(pts)-count,len(pts)))])
    ob=solid(name+suffix,pts,faces,mat,group,anchor)
    for p in ob.data.polygons[-2:]: p.use_smooth=False
    return ob

def place_pivot(anchor,pos):
    # Move the joint axis while keeping all descendants in world space.
    stored=[(o,o.matrix_world.copy()) for o in anchor.children]
    anchor.matrix_world = Matrix.Translation(pos)
    bpy.context.view_layer.update()
    for o,matrix in stored:
        o.matrix_world=matrix
    bpy.context.view_layer.update()

def trace(name, points, radius, mat, anchor):
    remove(name)
    return parent(geo.curve(name,points,radius,mat,'Light_Accents'),anchor)

def legs():
    for side,suffix in ((1,'R'),(-1,'L')):
        hip=objects['V6_Hip_Pivot_'+suffix]
        knee=objects['V6_Knee_Pivot_'+suffix]
        ankle=objects['V6_Ankle_Pivot_'+suffix]
        place_pivot(knee,(side*.135,0,.512))
        # Preserve the ankle-to-sole relation and seat the stance under the hips.
        parent(objects['Ankle_'+suffix],ankle)
        ankle.location.x += side*.021
        ankle.rotation_euler.z=side*math.radians(8)
        bpy.context.view_layer.update()
        for key in ('Foot_Shell_','Foot_Sole_','Foot_Heel_Light_'):
            ob=objects[key+suffix]
            center=Vector((side*.150,0,.104))
            ob.matrix_world=Matrix.Translation(center)@Matrix.Diagonal((1.10,1.10,1,1))@Matrix.Translation(-center)@ob.matrix_world
        loft('Thigh_',[
            (549,135,0,29,30,31),(549,135,0,34,36,36),(551,135,0,36,38,38),
            (563,134,1,37,41,42),(603,131,3,40,47,47),(700,117,6,53,60,66),
            (791,106,5,61,68,70),(837,102,2,58,65,66),(858,101,2,54,60,60),
            (869,100,2,51,55,57),(870,100,2,46,51,53)],
             side,suffix,white,'Legs',hip)
        for prefix in ('Knee_Core_','Knee_Axle_','Patella_'):
            remove(prefix+suffix)
        # Recessed axle and two machined reveal rings around the dark hinge.
        for label,x,r,d,mat,bevel in [
            ('Knee_Core_',135,38.5,68,graphite,5.0),
            ('Knee_Axle_',169,31,3.8,materials['V6_Graphite'],1.2),
            ('V67_Knee_Rim_',171,26.8,1.45,trim,.62),
            ('V67_Knee_Hub_',171.8,25.3,1.65,graphite,.70)]:
            parent(geo.cylinder(label+suffix,(side*x*.001,0,.512),r*.001,d*.001,mat,
                                (side,0,0),'Joints',bevel*.001),knee)
        shinrows=[
            (123,150,4,23,26,26),(123,150,4,27,30,30),(125,150,4,28,31,31),
            (144,150,5,28,33,32),(234,147,7,33,40,41),(334,143,9,44,52,61),
            (405,139,7,46,52,59),(447,136,2,39,45,43),
            (464,135,0,35,42,37),(474,135,0,33,40,35),(476,135,0,31,38,33),
            (476,135,0,28,36,30)]
        loft('Shin_',shinrows,side,suffix,white,'Legs',knee)
        # The knee guard follows the axle arc, narrowing to a lip on the shin.
        # Each row carries the abscissa, half width, central and lateral depths.
        rows=[(420,7,-44.3,-43),(427,13,-45,-42),(450,24,-46,-35),
              (470,29,-47,-30),(492,27,-48,-37),(514,26,-48,-41),
              (531,24,-44,-36),(542,20,-38,-33),(546,16,-34,-32),(547,10,-32,-31)]
        pts,faces=[],[]
        for i in range(73):
            z,rx,mid,edge=spline(rows,i/8)
            for j in range(57):
                t=2*j/56-1
                a=t*1.22
                x=rx*sin(a)/sin(1.22)
                y=mid+(edge-mid)*(1-cos(a))/(1-cos(1.22))
                # A non-folding projection onto XZ, including the flared ends.
                pts.append(Vector((side*135+x,y,z))*.001)
                if i and j:
                    k=i*57+j
                    faces.append((k-58,k-57,k,k-1))
        guard=skin('Patella_'+suffix,pts,faces,white,'Legs',knee,
                   Vector((side*.135,.024,.512)),.0032)
        guard['wall_direction']='Y, uniform return'
        points=[]
        for i in range(81):
            z,x,y,_,f,_=spline(shinrows,3.38+2.42*i/80)
            points.append((side*x*.001,(y-f)*.001-.00012,z*.001))
        trace('Shin_Light_'+suffix,points,.00148,light,knee)

def arms():
    for side,suffix in ((1,'R'),(-1,'L')):
        shoulder=objects['V6_Shoulder_Pivot_'+suffix]
        elbow=objects['V6_Elbow_Pivot_'+suffix]
        wrist=objects['V6_Wrist_Pivot_'+suffix]
        parent(objects['Wrist_'+suffix],wrist)
        # Recessed bearing carries the moulded cap over the upper arm.
        loft('Shoulder_Joint_',[
            (1278,206,0,20,27,27),(1283,201,0,24,31,31),
            (1315,184,0,34,39,39),(1368,176,0,32,45,45),
            (1398,174,0,27,36,36),(1412,174,0,20,24,24),
            (1415,174,0,12,10,10)],side,suffix,graphite,'Joints',shoulder)
        for key in ('Shoulder_Underlay_','Shoulder_Cap_'):
            ob=objects[key+suffix]
            inv=ob.matrix_world.inverted()
            for v in ob.data.vertices:
                p=ob.matrix_world@v.co
                h=min(1,max(0,(1.421-p.z)/.123))
                p.x=side*(.163+(.84+.13*h)*(side*p.x-.163)+.007*h)
                p.z-=.026*h*h
                p.y*=1+.04*h
                if key=='Shoulder_Underlay_':
                    p.x-=side*.0025
                    p.y*=.98
                v.co=inv@p
            ob.data.update()
        loft('Upper_Arm_',[
            (1120,241,0,25,27,27),(1121,241,0,31,34,34),
            (1126,240,0,32,35,36),(1187,226,2,36,40,43),
            (1250,214,3,39,44,47),(1288,207,2,35,41,43),
            (1294,206,2,32,38,38),(1296,206,2,25,32,32)],
            side,suffix,white,'Arms',shoulder)
        ob=objects['Forearm_'+suffix]
        inv=ob.matrix_world.inverted()
        for v in ob.data.vertices:
            p=ob.matrix_world@v.co
            p.x+=.10*(p.x-side*(.279-.032*(p.z-.865)/.20))
            v.co=inv@p
        ob.data.update()
        # Palms face the body. Hands and their dark cuffs move as a unit.
        for o in wrist.children:
            if '_Finger' in o.name or '_Thumb' in o.name:
                p=o.matrix_world.translation.copy()
                p.y+=max(0,.776-p.z)*.36
                o.matrix_world.translation=p
        wrist.rotation_euler.z=side*math.radians(57)
        elbow.rotation_euler.x=math.radians(-12)
        elbow.rotation_euler.y=side*math.radians(1.0)
        shoulder.rotation_euler.x=math.radians(4)
        shoulder.rotation_euler.y=side*math.radians(1.7)
    for o in s.objects:
        if o.name.startswith('Back_Vent'):
            o.location.y+=.0006
            o.scale.x*=1.43
            o.scale.y*=1.43

def stage():
    for ob in list(s.objects):
        if ob.type=='LIGHT':
            remove(ob.name)
    def softbox(name,p,t,power,w,h,color,gloss=True):
        data=bpy.data.lights.new(name,'AREA')
        data.shape='RECTANGLE'
        data.energy=power
        data.size=w
        data.size_y=h
        data.color=color
        ob=objects.new(name,data)
        bpy.data.collections['Studio'].objects.link(ob)
        ob.location=p
        ob.visible_glossy=gloss
        if name=='Soft return':
            data.use_nodes=True
            nodes=data.node_tree.nodes
            links=data.node_tree.links
            coord=nodes.new('ShaderNodeTexCoord')
            dist=nodes.new('ShaderNodeVectorMath')
            dist.operation='DISTANCE'
            dist.inputs[1].default_value=(.5,.5,0)
            links.new(coord.outputs['UV'],dist.inputs[0])
            fade=nodes.new('ShaderNodeValToRGB')
            fade.color_ramp.elements[0].color=(1,1,1,1)
            fade.color_ramp.elements[1].color=(0,0,0,1)
            fade.color_ramp.elements[1].position=.52
            links.new(dist.outputs['Value'],fade.inputs[0])
            links.new(fade.outputs[0],nodes.get('Emission').inputs[0])
        aim(ob,t)
    # Large indirect illumination plus separate reflection cards.
    softbox('North window',(-2.2,-1.7,3.8),(0,0,1.22),215,2.25,2.5,(1,.955,.90),False)
    softbox('Edge',(-1.6,.5,1.72),(0,-.045,1.28),69,.42,2.0,(1,.96,.93))
    softbox('Skylight',(.45,.35,3.65),(0,0,1.1),54,2.35,1.75,(.94,.97,1),False)
    softbox('Soft return',(2.15,.24,2.42),(0,-.02,1.55),37,2.1,2.55,(1,.975,.955))
    softbox('Pearl bounce',(.24,.56,2.85),(0,-.015,1.66),39,1.6,.79,(1,.965,.93))
    softbox('Rim',(1.0,1.4,2.5),(0,0,1.24),108,.45,1.65,(1,.97,.94))
    softbox('Cove',(-.25,.78,2.1),(-1.04,2.54,1.2),180,2.6,1.7,(1,1,1),False)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.18
    s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=.16
    for m in (white,materials['DB_White_Ceramic']):
        bs=m.node_tree.nodes['Principled BSDF']
        bs.inputs['Base Color'].default_value=(.445,.426,.407,1)
        bs.inputs['Roughness'].default_value=.32
        bs.inputs['Coat Weight'].default_value=.11
        # Fine differences in the satin clear coat. No displacement of the silhouette.
        tree=m.node_tree
        coords=tree.nodes.new('ShaderNodeTexCoord')
        noise=tree.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=780
        noise.inputs['Detail'].default_value=2
        mix=tree.nodes.new('ShaderNodeMapRange')
        mix.inputs['To Min'].default_value=.26
        mix.inputs['To Max'].default_value=.38
        tree.links.new(coords.outputs['Object'],noise.inputs['Vector'])
        tree.links.new(noise.outputs['Fac'],mix.inputs['Value'])
        tree.links.new(mix.outputs['Result'],bs.inputs['Roughness'])
    bs=materials['DB_Visor_Glass'].node_tree.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value=.126
    bs.inputs['Specular IOR Level'].default_value=.31
    bs=materials['DB_Optical_Glass'].node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=(.004,.023,.032,1)
    bs.inputs['Metallic'].default_value=.36
    bs.inputs['Roughness'].default_value=.12
    bs=light.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Strength'].default_value=5.5
    bs.inputs['Emission Color'].default_value=(1,.55,.215,1)
    s.cycles.max_bounces=6
    s.cycles.diffuse_bounces=3
    s.cycles.glossy_bounces=4
    s.cycles.use_denoising=True
    s.cycles.device='CPU'
    s.render.use_persistent_data=True
    s.render.engine='CYCLES'
    # Orthographic elevations must see the cyclorama instead of its underside.
    s.render.film_transparent=False

views={
    'head':((.93,-1.14,1.634),(0,-.016,1.598),144,1),
    'profile':((1.6,0,1.62),(0,-.017,1.599),161,1),
    'face':((0,-1.5,1.61),(0,-.02,1.596),149,1),
    'hero':((1.86,-3.67,1.35),(0,-.01,.875),77,.75),
    'portrait':((.80,-1.24,1.58),(0,-.017,1.463),78,.80),
    'front':((0,-2.5,.94),(0,0,.87),-1.855,.54),
    'side':((2.5,0,.94),(0,0,.87),-1.855,.54),
    'back':((0,2.5,.94),(0,0,.87),-1.855,.54),
    'knee':((.92,-1.12,.60),(.123,0,.476),137,1),
    'knee_side':((1.8,-.01,.478),(.123,0,.478),-0.31,1),
    'knee_back':((.74,1.3,.515),(.123,0,.478),150,1)
}

def camera(view):
    pos,target,focal,aspect=views[view]
    name='V67_'+view
    cam=objects.get(name)
    if not cam:
        cam=objects.new(name,bpy.data.cameras.new(name))
        bpy.data.collections['Studio'].objects.link(cam)
    cam.location=pos
    aim(cam,target)
    if focal<0:
        cam.data.type='ORTHO'
        cam.data.ortho_scale=-focal
    else:
        cam.data.type='PERSP'
        cam.data.lens=focal
    s.camera=cam
    # Keep the cyclorama behind the product, even on the rear elevation.
    turn=math.atan2(pos[0]-target[0],target[1]-pos[1])
    objects['V66_Cove'].rotation_euler.z=turn
    wash=objects['Cove']
    wash.location=(-sin(turn)*.84,cos(turn)*.84,2.1)
    aim(wash,(-sin(turn)*2.65,cos(turn)*2.65,1.1))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--views',default='head,profile,face')
    parser.add_argument('--size',type=int,default=540)
    parser.add_argument('--samples',type=int,default=8)
    parser.add_argument('--folder',default='v6_7_review')
    parser.add_argument('--save',action='store_true')
    parser.add_argument('--saved',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    dest=ROOT/'blender/scenes/danskbot_studio_v6_7_1.blend'
    global s,objects,materials
    if args.saved:
        bpy.ops.wm.open_mainfile(filepath=str(dest))
        s=bpy.context.scene
    else:
        head()
        legs()
        arms()
        stage()
        bpy.context.view_layer.update()
        for key in views:
            camera(key)
        camera('hero')
        s['Status']='V6.7 reference study | no mechanical validation | visual review pending'
        if args.save:
            s.render.filepath='//../../renders/previews/v6_7/'
            bpy.ops.wm.save_as_mainfile(filepath=str(dest))
            studio_collection=bpy.data.collections['Studio']
            for ob in list(studio_collection.objects):
                if ob.name=='V66_Cove' or ob.type in ('LIGHT','CAMERA'):
                    objects.remove(ob,do_unlink=True)
            bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/models/danskbot_master_v6_7_1.blend'))
            bpy.ops.wm.open_mainfile(filepath=str(dest))
            s=bpy.context.scene
    objects=bpy.data.objects
    materials=bpy.data.materials
    folder=ROOT/'renders/previews'/args.folder
    folder.mkdir(exist_ok=True,parents=True)
    s.cycles.samples=args.samples
    s.cycles.adaptive_min_samples=min(16,max(3,args.samples//4))
    s.cycles.adaptive_threshold=.015
    s.render.image_settings.color_depth='16' if args.samples>=48 else '8'
    yaw=objects['V6_4_Head_Yaw_Anchor']
    elbow=objects['V6_Elbow_Pivot_R']
    neutral=(yaw.rotation_euler.copy(),elbow.rotation_euler.copy())
    for view in filter(None,args.views.split(',')):
        yaw.rotation_euler,elbow.rotation_euler=neutral
        if view=='hero':
            yaw.rotation_euler.z+=math.radians(9)
            elbow.rotation_euler.x-=math.radians(10)
        camera(view)
        s.render.resolution_y=args.size
        s.render.resolution_x=round(args.size*views[view][-1])
        path=folder/('danskbot_v6_7_'+view+'.png')
        s.render.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        path.with_suffix('.json').write_text(json.dumps(dict(view=view,samples=args.samples,
            size=[s.render.resolution_x,args.size],sha256=digest(path),
            studio=digest(dest) if args.saved or args.save else None),indent=2))

if __name__=='__main__':
    main()

