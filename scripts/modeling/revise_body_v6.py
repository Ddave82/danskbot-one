"""V6 body refinement from immutable V5; no head rebuild or internal mechanics."""
import argparse, hashlib, json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(Path(__file__).parent))
from surface_geometry_v5 import objmesh, curve, cylinder
p=argparse.ArgumentParser()
p.add_argument('--draft',action='store_true');p.add_argument('--baseline',action='store_true')
p.add_argument('--silhouette',action='store_true')
p.add_argument('--views',default='front,side,back,hero_34,upper_body,arms_hands,hips_legs')
p.add_argument('--samples',type=int,default=64);p.add_argument('--resolution',type=int,default=1500)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
for path,digest in json.loads((ROOT/'docs/revision_6_input_hashes.json').read_text()).items():
    assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blender/models/danskbot_master_v5_archive.blend'))
s=bpy.context.scene

def delete(name):
    ob=bpy.data.objects.get(name)
    if ob:bpy.data.objects.remove(ob,do_unlink=True)

def pivot(ob,point):
    transform=Matrix.Translation(Vector(point))
    ob.data.transform(transform.inverted()@ob.matrix_world);ob.matrix_world=transform

def clone_mat(name,source,color,rough,metal=0):
    mat=bpy.data.materials[source].copy();mat.name=name
    bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
    return mat

made=[]
def cage(name,rows,mat,group,origin,q=.035,bottom_lift=0):
    """Individual 24-sided control sections: separate front/back depths, lateral
    offsets, shoulder slopes and foot instep. Support loops isolate flat caps.
    No rotational primitive and no large n-gon is subdivided.
    """
    delete(name);n=24;v=[]
    z0,x0,y0,w0,f0,b0=rows[0];z1,x1,y1,w1,f1,b1=rows[-1]
    rings=[(z0,x0,y0,w0*k,f0*k,b0*k) for k in [.001,.35,.80,.96]]
    rings+=rows
    rings += [(z1,x1,y1,w1*k,f1*k,b1*k) for k in [.96,.80,.35,.001]]
    for idx,(z,x,y,w,front,back) in enumerate(rings):
        for j in range(n):
            t=math.tau*j/n;sn,cs=math.sin(t),math.cos(t)
            xx=x+w*(sn+q*math.sin(3*t))/(1-q)
            yy=y-(front if cs>=0 else back)*(cs-q*math.cos(3*t))/(1-q)
            zz=z+bottom_lift*abs(sn)**2*max(0,1-(z-z0)/max(.001,z1-z0))**2*min(1,w/max(.001,w0))
            v.append((xx,yy,zz))
    faces=[]
    for i in range(len(rings)-1):
        for j in range(n):faces.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    v += [(x0,y0,z0),(x1,y1,z1)]
    for j in range(n):
        faces.append((len(v)-2,(j+1)%n,j));k=(len(rings)-1)*n
        faces.append((len(v)-1,k+j,k+(j+1)%n))
    ob=objmesh(name,v,faces,mat,group)
    mod=ob.modifiers.new('V6 shaped control cage','SUBSURF');mod.levels=2;mod.render_levels=2
    pivot(ob,origin);ob['V6_surface']='Individual asymmetric quad cage with support rings'
    made.append(name);return ob

def group_empty(name,point,objects,parent=None):
    ob=bpy.data.objects.new(name,None);s.collection.objects.link(ob);ob.location=point;ob.empty_display_size=.035
    bpy.context.view_layer.update()
    if parent:
        matrix=ob.matrix_world.copy();ob.parent=parent;ob.matrix_world=matrix
        bpy.context.view_layer.update()
    for item in objects:
        if item:
            matrix=item.matrix_world.copy();item.parent=ob;item.matrix_world=matrix
    return ob

def surface_curve(name,points,radius,mat,group,target):
    """Sample the evaluated shell so trim lines cannot float off its surface."""
    bpy.context.view_layer.update()
    ev=target.evaluated_get(bpy.context.evaluated_depsgraph_get())
    inv=ev.matrix_world.inverted();samples=[]
    for start,end in zip(points,points[1:]):
        for step in range(16):
            point=Vector(start).lerp(Vector(end),step/16)
            hit,co,normal,_=ev.closest_point_on_mesh(inv@point)
            assert hit,name
            samples.append(ev.matrix_world@co)
    hit,co,normal,_=ev.closest_point_on_mesh(inv@Vector(points[-1]))
    assert hit,name
    samples.append(ev.matrix_world@co)
    ob=curve(name,samples,radius,mat,group)
    matrix=ob.matrix_world.copy();ob.parent=target;ob.matrix_world=matrix
    return ob

if not a.baseline:
    white=clone_mat('V6_Warm_Shell','DB_White_Ceramic',(.61,.585,.54),.32)
    graphite=clone_mat('V6_Graphite','DB_Graphite',(.022,.026,.028),.38,.08)
    metal=clone_mat('V6_Joint_Finish','DB_Brushed_Metal',(.075,.085,.09),.36,.45)
    light=bpy.data.materials['DB_Light_Warm']
    # Retain chest curvature, lid wall and flag; shape the lower chest towards the waist.
    for name in ['Torso_Front_Lower','Torso_Back_Shell','Chest_Service_Hatch','Dannebrog','Service_Hatch_Recess']:
        ob=bpy.data.objects[name]
        if name!='Dannebrog' and name!='Service_Hatch_Recess':ob.data.materials[0]=white
        if name in ['Torso_Front_Lower','Torso_Back_Shell']:
            for vert in ob.data.vertices:
                w=max(0,min(1,(1.30-vert.co.z)/.253))
                vert.co.x*=1-.055*w*w
    # Two interlocking exterior waist forms replace the barrel-like connector.
    cage('Waist_Flexure',[(.965,0,.008,.088,.065,.063),(.972,0,.008,.095,.069,.067),
         (1.005,0,.006,.100,.073,.070),(1.035,0,.003,.094,.072,.067),(1.068,0,0,.088,.065,.061),
         (1.073,0,0,.086,.063,.060)],graphite,'Joints',(0,0,1.02),q=.07)
    for name in ['Pelvis_Front','Pelvis_Back','Hip_Cover_L','Hip_Cover_R']:delete(name)
    cage('Pelvis_Frame',[(.835,0,.006,.060,.051,.050),(.85,0,.006,.085,.059,.060),
         (.90,0,.005,.123,.069,.076),(.96,0,.004,.119,.066,.071),(.976,0,.004,.108,.064,.066)],graphite,'Joints',(0,0,.92),q=.07)
    cage('Pelvis_Integrated_Shell',[(.842,0,-.004,.043,.055,.050),(.85,0,-.004,.060,.067,.058),
         (.90,0,-.003,.123,.083,.085),(.945,0,0,.131,.081,.083),(.968,0,0,.120,.076,.078),
         (.976,0,0,.110,.070,.073)],white,'Torso',(0,0,.92),q=.055,bottom_lift=.045)
    # Fine separation lines define the curved hip plates without large empty gaps.
    for side in [-1,1]:
        surface_curve('V6_Hip_Panel_Seam_'+('L' if side<0 else 'R'),[(side*.042,-.060,.851),(side*.068,-.072,.880),(side*.089,-.073,.920),(side*.108,-.052,.955)],.00045,graphite,'Torso',bpy.data.objects['Pelvis_Integrated_Shell'])
    for side,suffix in [(-1,'L'),(1,'R')]:
        def rows(items):return [(z,side*x,y,w,f,b) for z,x,y,w,f,b in items]
        hip=bpy.data.objects.get('Hip_'+suffix)
        hip.scale*=.84
        cage('Hip_Outer_Shell_'+suffix,rows([(.856,.126,0,.022,.043,.047),
             (.864,.126,0,.028,.052,.054),(.895,.121,0,.033,.068,.068),
             (.937,.111,0,.032,.076,.075),(.960,.100,0,.024,.069,.068),
             (.964,.099,0,.022,.065,.065)]),white,'Torso',(0,0,.92),q=.065)
        for name in ['Shoulder_Cap_'+suffix,'Shoulder_Rim_'+suffix]:delete(name)
        shoulder=cage('Shoulder_Cap_'+suffix,rows([
            (1.291,.212,-.003,.023,.044,.037),(1.296,.211,-.003,.029,.050,.043),
            (1.325,.201,-.002,.042,.059,.054),(1.373,.194,0,.044,.061,.055),
            (1.403,.181,.001,.033,.050,.045),(1.419,.172,.003,.018,.034,.032),
            (1.422,.171,.003,.015,.030,.028)]),white,'Arms',(side*.181,0,1.357),q=.055)
        # The seam follows the outer shoulder contour shown in the side reference.
        surface_curve('V6_Shoulder_Seam_'+suffix,[(side*.232,-.020,1.397),(side*.238,-.042,1.370),
            (side*.239,-.040,1.337),(side*.235,-.026,1.311)],.00045,graphite,'Arms',shoulder)
        upper=cage('Upper_Arm_'+suffix,rows([
            (1.121,.238,0,.027,.030,.030),(1.126,.238,0,.029,.032,.032),
            (1.173,.231,.002,.032,.034,.039),(1.247,.216,.003,.035,.039,.044),
            (1.289,.208,.002,.032,.041,.041),(1.295,.207,.002,.030,.039,.039)]),white,'Arms',(side*.181,0,1.357),q=.065)
        fore=cage('Forearm_'+suffix,rows([
            (.865,.279,-.003,.021,.024,.023),(.872,.278,-.003,.023,.026,.025),
            (.924,.273,-.001,.029,.034,.030),(.986,.258,.002,.036,.041,.034),
            (1.035,.250,.004,.032,.036,.034),(1.059,.247,.004,.026,.030,.029),
            (1.064,.247,.004,.025,.028,.028)]),white,'Arms',(side*.241,0,1.093),q=.065)
        for part in ['Elbow_Core_','Elbow_Axle_','Wrist_','Knee_Core_','Knee_Axle_','Ankle_','Hip_']:
            ob=bpy.data.objects.get(part+suffix)
            if ob:ob.data.materials[0]=graphite if 'Axle' not in part else metal
        delete('Forearm_Light_'+suffix)
        curve('Forearm_Light_'+suffix,[(side*.254,-.034,1.025),(side*.262,-.039,.987),
              (side*.274,-.031,.925),(side*.278,-.026,.891)],.00115,light,'Light_Accents')
        # Larger articulated hand about the wrist, preserving four fingers and thumb.
        wrist=Vector((side*.280,-.005,.852))
        hands=[]
        for ob in list(bpy.data.collections['Hands'].objects):
            if ob.name=='Palm_'+suffix or ob.name.startswith((suffix+'_Finger',suffix+'_Thumb')):
                ob.matrix_world=Matrix.Translation(wrist)@Matrix.Diagonal((1.16,1.22,1.24,1))@Matrix.Translation(-wrist)@ob.matrix_world
                ob.data.materials[0]=graphite if 'Joint' in ob.name else white;hands.append(ob)
        delete('Palm_'+suffix)
        palm=cage('Palm_'+suffix,rows([(.763,.294,-.007,.031,.020,.016),(.770,.293,-.007,.035,.022,.019),
             (.800,.288,-.006,.036,.025,.022),(.827,.283,-.005,.027,.024,.023),(.835,.281,-.005,.023,.021,.021)]),white,'Hands',wrist,q=.08)
        hands=[o for o in bpy.data.collections['Hands'].objects if o.name=='Palm_'+suffix or o.name.startswith((suffix+'_Finger',suffix+'_Thumb'))]
        # Tapered cuffs enclose the wrist transition rather than ending abruptly.
        cage('Wrist_Cuff_'+suffix,rows([(.834,.281,-.005,.021,.021,.021),(.840,.281,-.005,.024,.024,.023),
             (.852,.280,-.004,.024,.025,.024),(.858,.280,-.004,.022,.024,.023)]),graphite,'Joints',wrist,q=.04)
        thigh=cage('Thigh_'+suffix,rows([
             (.518,.123,.002,.031,.035,.037),(.525,.123,.002,.033,.038,.039),
             (.590,.121,.004,.037,.046,.048),(.700,.113,.006,.047,.058,.064),
             (.800,.104,.004,.056,.064,.065),(.858,.102,.002,.051,.056,.057),
             (.870,.101,.002,.048,.051,.054)]),white,'Legs',(side*.098,0,.874),q=.065)
        delete('Patella_'+suffix)
        cage('Patella_'+suffix,rows([(.425,.123,-.041,.018,.014,.009),(.431,.123,-.042,.024,.016,.010),
             (.465,.123,-.045,.030,.017,.012),(.497,.123,-.044,.029,.016,.012),
             (.510,.123,-.040,.023,.013,.010),(.513,.123,-.038,.020,.010,.009)]),white,'Legs',(side*.123,0,.478),q=.09)
        shin=cage('Shin_'+suffix,rows([
             (.125,.129,.003,.024,.028,.025),(.132,.129,.003,.026,.031,.027),
             (.205,.128,.005,.030,.038,.034),(.306,.126,.008,.040,.047,.052),
             (.385,.124,.006,.042,.046,.051),(.427,.123,.002,.032,.036,.035),
             (.437,.123,0,.028,.032,.032)]),white,'Legs',(side*.123,0,.478),q=.065)
        delete('Shin_Light_'+suffix)
        curve('Shin_Light_'+suffix,[(side*.123,-.041,.377),(side*.126,-.042,.313),
              (side*.128,-.033,.235),(side*.129,-.028,.175)],.0013,light,'Light_Accents')
        cage('Foot_Sole_'+suffix,rows([(.012,.129,-.044,.044,.095,.091),(.015,.129,-.044,.049,.102,.097),
             (.026,.129,-.044,.050,.103,.098),(.030,.129,-.044,.049,.101,.096)]),graphite,'Feet',(side*.129,0,.104),q=.095)
        foot=cage('Foot_Shell_'+suffix,rows([(.031,.129,-.044,.048,.100,.095),(.037,.129,-.044,.049,.102,.094),
             (.051,.129,-.044,.048,.099,.089),(.065,.129,-.025,.044,.095,.066),
             (.085,.129,-.002,.035,.060,.043),(.111,.129,.004,.028,.034,.028),
             (.116,.129,.005,.027,.031,.027)]),white,'Feet',(side*.129,0,.104),q=.075)
        delete('Foot_Heel_Light_'+suffix)
        curve('Foot_Heel_Light_'+suffix,[(side*(.129+.048),-.071,.035),(side*(.129+.048),-.025,.035),
             (side*(.129+.042),.036,.035),(side*.129,.053,.035)],.0012,light,'Light_Accents')
        # Transform hierarchy is prepared, but is explicitly not a complete rig.
        armroot=group_empty('V6_Shoulder_Pivot_'+suffix,(side*.181,0,1.357),[shoulder,upper])
        elbowroot=group_empty('V6_Elbow_Pivot_'+suffix,(side*.241,0,1.093),[fore,bpy.data.objects.get('Forearm_Light_'+suffix)],armroot)
        group_empty('V6_Wrist_Pivot_'+suffix,wrist,hands+[bpy.data.objects['Wrist_Cuff_'+suffix]],elbowroot)
        legroot=group_empty('V6_Hip_Pivot_'+suffix,(side*.098,0,.874),[thigh])
        kneeroot=group_empty('V6_Knee_Pivot_'+suffix,(side*.123,0,.478),[shin,bpy.data.objects['Patella_'+suffix],bpy.data.objects.get('Shin_Light_'+suffix)],legroot)
        group_empty('V6_Ankle_Pivot_'+suffix,(side*.129,0,.104),[foot,bpy.data.objects['Foot_Sole_'+suffix],bpy.data.objects.get('Foot_Heel_Light_'+suffix)],kneeroot)
    s['V6_components']=json.dumps(made)
    s['Status']='V6 outer-body refinement; visual acceptance pending; V5 head unchanged'

# Same cameras, world and lights for baseline and revision.
configs={
 'front':((0,-6,.87),(0,0,.87),1.98),'side':((6,0,.87),(0,0,.87),1.98),
 'back':((0,6,.87),(0,0,.87),1.98),'hero_34':((2.7,-4.5,1.95),(0,0,.87),1.98),
 'upper_body':((.75,-1.7,1.76),(0,0,1.35),.86),
 'arms_hands':((.65,-1.8,1.22),(.19,0,1.05),.85),
 'hips_legs':((1.5,-3,1.05),(0,0,.53),1.18)}
for name,(pos,target,scale) in configs.items():
    ob=bpy.data.objects.get('Camera_'+name)
    if not ob:
        data=bpy.data.cameras.new(name);ob=bpy.data.objects.new('Camera_'+name,data);bpy.data.collections['Studio'].objects.link(ob)
    ob.location=pos;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
    ob.data.type='ORTHO';ob.data.ortho_scale=scale
folder=ROOT/('renders/previews/v6_draft' if a.draft else 'renders/previews');folder.mkdir(exist_ok=True,parents=True)
bpy.context.view_layer.update()
setup={'cameras':{name:{'matrix':[list(r) for r in bpy.data.objects['Camera_'+name].matrix_world],'scale':bpy.data.objects['Camera_'+name].data.ortho_scale} for name in configs},
       'lights':{ob.name:{'location':list(ob.location),'rotation':list(ob.rotation_euler),'energy':ob.data.energy} for ob in s.objects if ob.type=='LIGHT'}}
if not a.draft:
    (folder/('v6_matched_v5_setup.json' if a.baseline else 'v6_setup.json')).write_text(json.dumps(setup,indent=2)+'\n')
if a.silhouette:
    mat=bpy.data.materials.new('V6_Silhouette');mat.use_nodes=True
    nodes=mat.node_tree.nodes;nodes.clear();em=nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(0,0,0,1)
    out=nodes.new('ShaderNodeOutputMaterial');mat.node_tree.links.new(em.outputs[0],out.inputs['Surface'])
    s.view_layers[0].material_override=mat;s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA'
s.cycles.samples=24 if a.draft else a.samples;s.cycles.use_denoising=True
s.render.image_settings.color_depth='8' if a.draft else '16'
def config(view):
    size=800 if a.draft else a.resolution
    s.render.resolution_y=size;s.render.resolution_x=int(size*.75) if view in ['front','side','back','hero_34'] else size
    s.camera=bpy.data.objects['Camera_'+view];bpy.data.objects['Studio_Floor'].hide_render=view not in ['front','side','back','hero_34','hips_legs']
    prefix='danskbot_v5_matched_' if a.baseline else 'danskbot_v6_'
    if a.silhouette:
        prefix='danskbot_v6_silhouette_';bpy.data.objects['Studio_Floor'].hide_render=True
    s.render.filepath=str(folder/(prefix+view+'.png'))
config('hero_34')
if not a.draft and not a.baseline and not a.silhouette:bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/models/danskbot_master_v6.blend'))
for view in filter(None,a.views.split(',')):
    config(view);bpy.ops.render.render(write_still=True);print('V6_RENDER_SAVED',view,flush=True)
config('hero_34')
if not a.draft and not a.baseline and not a.silhouette:
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/models/danskbot_master_v6.blend'))
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/models/danskbot_master.blend'))
print('V6_COMPLETE',flush=True)
