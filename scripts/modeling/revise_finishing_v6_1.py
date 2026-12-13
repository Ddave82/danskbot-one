"""Focused, programmed shell topology for V6.1. No claim of manual retopology."""
import argparse, hashlib, json, math, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector, Matrix
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(Path(__file__).parent))
from surface_geometry_v5 import interpolate
parser=argparse.ArgumentParser()
parser.add_argument('--draft',action='store_true')
parser.add_argument('--baseline',action='store_true')
parser.add_argument('--build-only',action='store_true',help='Save geometry for inspection without rendering')
parser.add_argument('--views',default='front,side,back,hero_34,shoulder_detail,waist_pelvis')
a=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
for p,h in json.loads((ROOT/'docs/revision_6_1_input_hashes.json').read_text()).items():
    assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blender/models/danskbot_master_v6_archive.blend'))
s=bpy.context.scene
made=[]

def remove(name):
    ob=bpy.data.objects.get(name)
    if ob:bpy.data.objects.remove(ob,do_unlink=True)

def parent_to(ob,parent):
    bpy.context.view_layer.update()
    transform=ob.matrix_world.copy();ob.parent=parent;ob.matrix_world=transform

def mesh(name,verts,faces,mat,collection,origin,parent=None,sub=0,wall=0):
    remove(name)
    me=bpy.data.meshes.new(name+'_Mesh');me.from_pydata(verts,[],faces);me.update()
    ob=bpy.data.objects.new(name,me);bpy.data.collections[collection].objects.link(ob)
    # Explicit face orientation avoids negative-scale mirrored normals.
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    for face in me.polygons:face.use_smooth=True
    me.materials.append(mat)
    transform=Matrix.Translation(Vector(origin));me.transform(transform.inverted());ob.matrix_world=transform
    if sub:
        m=ob.modifiers.new('Controlled shell subdivision','SUBSURF');m.levels=sub;m.render_levels=sub
    if wall:
        m=ob.modifiers.new('Inward shell wall','SOLIDIFY');m.thickness=wall;m.offset=-1;m.use_even_offset=True
        m=ob.modifiers.new('Manufactured edge radius','BEVEL');m.width=.00045;m.segments=3
    if parent:parent_to(ob,parent)
    ob['V6_1_method']='Programmed component-specific control mesh; not manual retopology'
    made.append(name);return ob

def material(name,source,roughness):
    mat=bpy.data.materials[source].copy();mat.name=name
    bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=roughness
    bs.inputs['Metallic'].default_value=.12;bs.inputs['Coat Weight'].default_value=0
    return mat

# Eight individually placed boundary landmarks, ordered around the side view.
SHOULDER=[(.176,0,1.418),(.169,-.042,1.407),(.171,-.057,1.365),(.201,-.039,1.300),
          (.211,0,1.288),(.201,.038,1.303),(.172,.055,1.366),(.169,.040,1.407)]
def shoulder_patch(side,suffix,mat,under=False):
    centre=Vector((.247,0,1.365));verts=[]
    radii=[1,.96,.76,.43]
    for r in radii:
        for point in SHOULDER:
            p=centre.lerp(Vector(point),r)
            # Convex outward flank with no vertical flat cap or pole fan.
            p.x=centre.x+(point[0]-centre.x)*r*r
            if under:
                p.y*=1.022;p.z=1.365+(p.z-1.365)*1.022;p.x-=.004
            p.x*=side;verts.append(tuple(p))
    centre.x=side*(centre.x-(.004 if under else 0));verts.append(tuple(centre))
    faces=[]
    for k in range(3):
        for j in range(8):faces.append((k*8+j,k*8+(j+1)%8,(k+1)*8+(j+1)%8,(k+1)*8+j))
    for j in range(0,8,2):faces.append((32,24+j,24+(j+1)%8,24+(j+2)%8))
    # Winding of the patch must point laterally outward before Solidify.
    if side>0:faces=[tuple(reversed(f)) for f in faces]
    ob=mesh(('Shoulder_Underlay_' if under else 'Shoulder_Cap_')+suffix,verts,faces,mat,'Arms',
            (side*.181,0,1.357),bpy.data.objects['V6_Shoulder_Pivot_'+suffix],sub=2,wall=.003 if under else .002)
    # Recalculate on an open patch is sign-ambiguous; force the lateral direction.
    if sum(f.normal.x for f in ob.data.polygons)*side<0:
        bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free()
    return ob

# Pelvic belt boundaries in front/side/back, in metres, mirrored around X.
# Each row = angle, X, Y, bottom Z, top X, top Y, top Z.
HIP_ROWS=[(0,0,-.071,.847,0,-.070,.975),
 (22.5,.036,-.075,.857,.042,-.068,.982),
 (45,.080,-.071,.883,.074,-.056,.995),
 (67.5,.122,-.045,.903,.094,-.033,1.008),
 (90,.143,0,.913,.103,0,1.012),
 (112.5,.123,.054,.905,.094,.039,1.006),
 (135,.082,.080,.879,.074,.063,.991),
 (157.5,.040,.085,.856,.042,.073,.980),
 (180,0,.085,.849,0,.082,.975)]

def hip_point(angle,t):
    angle=angle%360;side=1
    if angle>180:angle=360-angle;side=-1
    x,y,z,xt,yt,zt=interpolate(HIP_ROWS,angle)
    # Common boundary geometry; shallow convexity between support edges.
    return (side*((1-t)*x+t*xt+.0018*math.sin(math.pi*t)*math.sin(math.radians(angle))),
            (1-t)*y+t*yt,z*(1-t)+zt*t)

def pelvic_panel(name,lo,hi,mat):
    # Angular edge loops leave a real ~1 mm gap between separate shell parts.
    angles=[lo+.26,lo+.9]+[lo+(hi-lo)*i/6 for i in range(1,6)]+[hi-.9,hi-.26]
    levels=[0,.025,.25,.5,.75,.975,1];verts=[hip_point(ang,t) for t in levels for ang in angles]
    faces=[];n=len(angles)
    for k in range(len(levels)-1):
        for j in range(n-1):faces.append((k*n+j,k*n+j+1,(k+1)*n+j+1,(k+1)*n+j))
    ob=mesh(name,verts,faces,mat,'Torso',(0,0,.92),sub=2,wall=.0025)
    # Consistent outward radial direction for the uncapped panel.
    score=sum(f.normal.x*f.center.x+f.normal.y*f.center.y for f in ob.data.polygons)
    if score<0:
        bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free()
    return ob

def hinge(name,side,suffix,center,width,radius,mat,parent):
    # Machined hinge housing: axial section, explicitly rounded lips and inset faces.
    # This rotational section describes a joint, never an exterior body shell.
    edge=min(.004,width*.22)
    profile=[(-width/2,0),(-width/2,radius*.77),(-width/2+edge*.375,radius*.94),
      (-width/2+edge,radius), (width/2-edge,radius),
      (width/2-edge*.375,radius*.94),(width/2,radius*.77),(width/2,0)]
    n=64;verts=[]
    # Pole rings use tiny nonzero radii, then close with planar n-gons without subdivision.
    for x,r in profile:
        r=max(r,.0001)
        for j in range(n):
            ang=2*math.pi*j/n
            verts.append((center[0]+x,center[1]+r*math.cos(ang),center[2]+r*math.sin(ang)))
    faces=[]
    for k in range(len(profile)-1):
        for j in range(n):faces.append((k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j))
    faces.extend([tuple(reversed(range(n))),tuple((len(profile)-1)*n+j for j in range(n))])
    ob=mesh(name+'_'+suffix,verts,faces,mat,'Joints',center,parent)
    # Flat axial end faces, smooth circumference; no inherited custom normals.
    for poly in ob.data.polygons:
        if abs(poly.normal.x)>.999:poly.use_smooth=False
    return ob

if not a.baseline:
    white=bpy.data.materials['V6_Warm_Shell']
    graphite=material('V6_1_Satin_Graphite','V6_Graphite',.48)
    for suffix,side in [('L',-1),('R',1)]:
        remove('V6_Shoulder_Seam_'+suffix)
        shoulder_patch(side,suffix,graphite,under=True)
        shoulder_patch(side,suffix,white)
        joint=bpy.data.objects['Shoulder_Joint_'+suffix]
        joint.data.materials[0]=graphite;parent_to(joint,bpy.data.objects['V6_Shoulder_Pivot_'+suffix])
        for part,z,x,w,r in [('Elbow',1.093,.241,.052,.033),('Knee',.478,.123,.059,.037)]:
            parent=bpy.data.objects['V6_'+part+'_Pivot_'+suffix]
            hinge(part+'_Core',side,suffix,(side*x,0,z),w,r,graphite,parent)
            hinge(part+'_Axle',side,suffix,(side*(x+w/2+.001),0,z),.004,r*.63,graphite,parent)
        hip=bpy.data.objects['Hip_'+suffix]
        hip.scale*=.92;hip.data.materials[0]=graphite
        parent_to(hip,bpy.data.objects['V6_Hip_Pivot_'+suffix])
    for name in ['V6_Hip_Panel_Seam_L','V6_Hip_Panel_Seam_R','Hip_Outer_Shell_L','Hip_Outer_Shell_R','Pelvis_Integrated_Shell']:
        remove(name)
    for name,lo,hi in [('Pelvis_Front_Panel',-45,45),('Pelvis_Side_R',45,135),
                       ('Pelvis_Back_Panel',135,225),('Pelvis_Side_L',225,315)]:
        pelvic_panel(name,lo,hi,white)
    # Local adjustment of the existing waist, preserving its connectivity.
    ob=bpy.data.objects['Waist_Flexure'];ob.data.materials[0]=graphite
    for v in ob.data.vertices:
        world=ob.matrix_world@v.co
        t=max(0,min(1,(world.z-.965)/.108))
        # Remove middle barrel bulge; widen only the transition into the new belt.
        factor=1-.055*math.sin(math.pi*t)**2+.025*(1-t)**2
        v.co.x*=factor;v.co.y*=1-.025*math.sin(math.pi*t)**2
        inset=1-.11*max(0,1-(world.z-.965)/.080)
        v.co.x*=inset;v.co.y*=inset
    frame=bpy.data.objects['Pelvis_Frame'];frame.data.materials[0]=graphite
    # Recess the backing below the white belt; avoid a broad exposed crotch block.
    for v in frame.data.vertices:
        w=frame.matrix_world@v.co
        v.co.x*=.88;v.co.y*=.88
        if w.z<.90:
            t=min(1,(.90-w.z)/.065)
            v.co.x*=1-.15*t;v.co.y*=1-.12*t
    s['V6_1_components']=json.dumps(made)
    s['Status']='V6.1 focused outer-shell study; no visual release; head/chest preserved'

# Full-body camera/light configurations match V6 exactly. Detail cameras are also
# rendered from the unmodified archived V6 for an honest before/after comparison.
configs={'front':((0,-6,.87),(0,0,.87),1.98),'side':((6,0,.87),(0,0,.87),1.98),
 'back':((0,6,.87),(0,0,.87),1.98),'hero_34':((2.7,-4.5,1.95),(0,0,.87),1.98),
 'shoulder_detail':((.95,-1.4,1.65),(.17,0,1.345),.40),
 'waist_pelvis':((.95,-1.6,1.2),(0,0,.985),.49)}
for name,(position,target,scale) in configs.items():
    ob=bpy.data.objects.get('Camera_'+name)
    if not ob:
        data=bpy.data.cameras.new(name);ob=bpy.data.objects.new('Camera_'+name,data);bpy.data.collections['Studio'].objects.link(ob)
    ob.location=position;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
    ob.data.type='ORTHO';ob.data.ortho_scale=scale
bpy.context.view_layer.update()
setup={'cameras':{k:{'matrix':[list(r) for r in bpy.data.objects['Camera_'+k].matrix_world],'scale':v[2]} for k,v in configs.items()},
       'lights':{o.name:{'matrix':[list(r) for r in o.matrix_world],'energy':o.data.energy,'color':list(o.data.color),'size':o.data.size if hasattr(o.data,'size') else None} for o in s.objects if o.type=='LIGHT'},
       'exposure':s.view_settings.exposure,'view_transform':s.view_settings.view_transform,'look':s.view_settings.look}
folder=ROOT/('renders/previews/v6_1_draft' if a.draft else 'renders/previews');folder.mkdir(exist_ok=True,parents=True)
prefix='danskbot_v6_matched_6_1_' if a.baseline else 'danskbot_v6_1_'
if not a.draft:(folder/(prefix+'setup.json')).write_text(json.dumps(setup,indent=2)+'\n')
s.cycles.samples=24 if a.draft else 96;s.cycles.use_denoising=True
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8' if a.draft else '16'
s.render.film_transparent=False
size=800 if a.draft else 1500
for view in ([] if a.build_only else a.views.split(',')):
    s.camera=bpy.data.objects['Camera_'+view]
    s.render.resolution_y=size;s.render.resolution_x=int(size*.75) if view in ['front','side','back','hero_34'] else size
    bpy.data.objects['Studio_Floor'].hide_render=view in ['shoulder_detail','waist_pelvis']
    s.render.filepath=str(folder/(prefix+view+'.png'));bpy.ops.render.render(write_still=True)
    print('V6_1_RENDER_SAVED',view,flush=True)
s.camera=bpy.data.objects['Camera_hero_34'];s.render.resolution_x=int(size*.75);s.render.resolution_y=size
bpy.data.objects['Studio_Floor'].hide_render=False
if not a.draft and not a.baseline:
    s.render.filepath=str(folder/'danskbot_v6_1_hero_34.png')
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/models/danskbot_master_v6_1.blend'))
print('V6_1_COMPLETE',flush=True)
