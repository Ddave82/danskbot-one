"""Matched Cycles plates for the DanskBot interior study. Blender 4.5 LTS."""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/modeling'))
import surface_geometry_v5 as geo

STUDIO = ROOT/'blender/scenes/danskbot_studio_v6_7_1.blend'
CUT = ROOT/'blender/scenes/danskbot_cutaway_v6_7_1.blend'
DEST = ROOT/'blender/scenes/danskbot_inside_v6_7_1.blend'
FRAMES = {'shell': 1, 'xray': 2, 'board': 3}
GROUP = 'Inside | detail'
SOURCES = {
    STUDIO: '2ee3e8f847f61bf4f94bd888b3d548c9249d78459e4d56866b3dcbfddd65150d',
    CUT: '7f11d66f77e87b17c6bda7514ea3251fdc1895530b0b8f252bf1eb2a6052c90a',
}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def mm(v):
    return Vector(v)*.001

def collection(name):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col

def block(name, pos, dimensions, mat, radius=.45):
    w,d,h = dimensions
    verts = [mm(pos)+mm((a*w/2,b*d/2,c*h/2)) for c in (-1,1)
             for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    faces = [(0,3,2,1),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
    ob = geo.objmesh(name,verts,faces,mat,GROUP)
    be = ob.modifiers.new('Rolled perimeter','BEVEL')
    be.width = min(radius,min(dimensions)*.46)*.001
    be.segments = 4
    ob.modifiers.new('Face normals','WEIGHTED_NORMAL')
    return ob

def disc(name, pos, r, depth, mat, sides=64):
    x,y,z = pos
    verts = [mm((x+r*math.cos(i*math.tau/sides),y+depth*k,z+r*math.sin(i*math.tau/sides)))
             for k in (-.5,.5) for i in range(sides)]
    faces = [tuple(range(sides)),tuple(reversed(range(sides,sides*2)))]
    for i in range(sides):
        j = (i+1)%sides
        faces.append((j,i,i+sides,j+sides))
    ob = geo.objmesh(name,verts,faces,mat,GROUP)
    for face in ob.data.polygons[:2]:
        face.use_smooth=False
    be = ob.modifiers.new('Edge bevel','BEVEL')
    be.width = min(depth*.21,r*.12)*.001
    be.segments = 3
    return ob

def wire(name, points, r, mat):
    return geo.curve(name,[mm(p) for p in points],r*.001,mat,GROUP)

def register(ob, frames):
    # Three keyed still states, not a kinematic simulation.
    for frame in FRAMES.values():
        ob.hide_render = ob.hide_viewport = frame not in frames
        for prop in ['hide_render','hide_viewport']:
            ob.keyframe_insert(data_path=prop,frame=frame)

def ghost(name, colour, power, opacity):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    def node(kind,x,y):
        ob = tree.nodes.new('ShaderNode'+kind)
        ob.location = (x,y)
        return ob
    rim = node('LayerWeight',-600,150)
    rim.inputs['Blend'].default_value=.36
    ramp = node('ValToRGB',-360,200)
    ramp.color_ramp.elements[0].color=(*([opacity]*3),1)
    ramp.color_ramp.elements[1].color=(.76,.76,.76,1)
    ramp.color_ramp.interpolation='EASE'
    glass = node('BsdfTransparent',-55,0)
    edge = node('Emission',-55,-160)
    edge.inputs[0].default_value=(*colour,1)
    edge.inputs[1].default_value=power
    mix = node('MixShader',185,170)
    out = node('OutputMaterial',410,170)
    for a,b in [(rim.outputs['Facing'],ramp.inputs[0]),(ramp.outputs[0],mix.inputs[0]),
                (glass.outputs[0],mix.inputs[1]),(edge.outputs[0],mix.inputs[2]),
                (mix.outputs[0],out.inputs[0])]:
        tree.links.new(a,b)
    return mat

def optics_and_board():
    obs, mats = bpy.data.objects, bpy.data.materials
    carbon, aluminium, copper = [mats[n] for n in ('V67_Carbon','V67_Milled','V67_Copper')]
    board = geo.material('Inside | petrol solder mask',(.009,.051,.056),.29,.21)
    gold = geo.material('Inside | contacts',(.71,.385,.121),.29,.77)
    satin = geo.material('Inside | milled edges',(.43,.45,.46),.29,.78)
    graphite = geo.material('Inside | charcoal',(.026,.032,.037),.28,.27)
    lens = geo.material('Inside | lens coating',(.003,.029,.058),.11,.36)
    lens.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.72
    # Deep blue convex glass, retaining the positions of the original three optics.
    for x in (-33,0,33):
        disc('Iris seat',(x,-119,1340),7.25,1.3,graphite)
        disc('Aperture lip',(x,-119.55,1340),6.2,.65,satin)
        disc('Aperture',(x,-120,1340),5.87,.6,carbon)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,location=mm((x,-120.2,1340)))
        ob=bpy.context.object
        ob.name='Inside | lens'
        ob.scale=(.0054,.0025,.0054)
        for col in list(ob.users_collection):
            col.objects.unlink(ob)
        bpy.data.collections[GROUP].objects.link(ob)
        ob.data.materials.append(lens)
        for f in ob.data.polygons:
            f.use_smooth=True
    for side in (-1,1):
        for z in (1330,1350):
            disc('Optics pin',(side*48,-113.6,z),1.25,1.3,satin)
    # The display board sits behind the heat sink. All proportions are illustrative.
    block('PCB outline',(0,-77,1275),(114,4,82),board,1.7)
    block('Processor carrier',(0,-80.4,1274),(42,3,39),graphite,1.3)
    block('Processor rim',(0,-82.3,1274),(36,1.6,34),gold,.6)
    block('Heat spreader',(0,-83.3,1274),(34.5,1.6,32.5),aluminium,.8)
    block('Centre die',(0,-84.2,1274),(22,.45,21),graphite,.2)
    for side in (-1,1):
        # Trace bundles with diagonal transitions and paired via rows.
        for i in range(14):
            z=1247+i*4.1
            q=-1 if i<7 else 1
            wire('Etched path',[(side*x,-79.1,h) for x,h in [
                (12,z-q*11),(20,z-q*11),(31,z),(46,z),(51,z+q*3)]],.145,gold)
            disc('Via',(side*51,-79.2,z+q*3),.55,.29,gold,12)
        for idx in range(4):
            z=1253+idx*14
            block('IC',(side*34,-80.55,z),(13,2.9,10.8),carbon)
            for x in (26.8,41.2):
                for i in range(6):
                    block('Lead',(side*x,-79.7,z-4+i*1.6),(1.4,1.2,.64),satin,.08)
            for i in range(3):
                block('SMD',(side*46,-80.15,z-3+i*3),(3.8,2,1.5),aluminium,.17)
        for z in (1244,1305):
            for i in range(7):
                x=side*(2.45+i*3.1)
                block('Bank',(x,-80.5,z),(1.96,2.7,7),gold,.25)
                block('Sleeve',(x,-80.8,z),(2,2.8,4.4),graphite,.2)
        for z in (1241,1309):
            disc('Standoff',(side*50,-82,z),3.1,6,satin)
            disc('Hex recess',(side*50,-85.1,z),1.56,.36,carbon,6)
        for z in (1178,1218):
            disc('Pack fastener',(side*38,-107,z),2.6,1.7,satin)
            disc('Fastener socket',(side*38,-108,z),1.3,.4,carbon,6)
        # Clamped copper harnesses visible beside the upper camera assembly.
        for k in (0,1):
            wire('Harness',[(side*(74+3*k+6*math.sin(i*math.pi/48)),
                              -76-11*math.sin(i*math.pi/48),1291+i*1.8) for i in range(49)],
                 1.15,copper if k else graphite)
        for z in (1295,1376):
            block('Socket',(side*76,-78,z),(13,13,16),graphite,2)
            block('Socket edge',(side*76,-85,z),(10,2,5),satin,.9)
    # Retain the cooling fins, with a shallower backing to clear the circuit board.
    finbase=obs['Fin base']
    for v in finbase.data.vertices:
        v.co.y=-.093+(v.co.y+.085)*.42
    finbase.data.update()
    carrier=obs.new('Inside | cooling assembly',None)
    bpy.data.collections[GROUP].objects.link(carrier)
    for ob in list(bpy.data.collections['V67_Concept'].objects):
        if ob.name.split('.')[0] in ('Fin','Fin base'):
            ob.parent=carrier
    for x in (-45,45):
        for z in (1246,1302):
            bolt=disc('Assembly retainer',(x,-83,z),2,11,aluminium)
            bolt.parent=carrier
    offset=Vector((-186,-177,-10))
    for frame in FRAMES.values():
        carrier.location=mm(offset) if frame==3 else Vector()
        carrier.keyframe_insert(data_path='location',frame=frame)
    leader=geo.material('Inside | alignment',(.15,.26,.31),.4)
    bs=leader.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value=(.24,.64,.85,1)
    bs.inputs['Emission Strength'].default_value=1.5
    for z in (1246,1302):
        origin=Vector((-46,-90,z))
        for i in range(24):
            guide=wire('Alignment guide',[origin+offset*(k/24) for k in (i,i+.52)],.53,leader)
            register(guide,{3})
    # Subtle seating detail along the bottom of the sensor cassette.
    for x in (-39,39):
        block('Camera foot',(x,-92,1317),(14,24,7),aluminium)
    for side in (-1,1):
        block('Shoulder liner',(side*129,-32,1348),(25,32,89),graphite,10)
        for i in range(7):
            block('Shoulder rib',(side*128,-48,1318+10*i),(15,5,4),carbon,1)
        for i in range(3):
            block('Battery latch',(side*51,-95,1187+10*i),(6,9,7),graphite,1)
    obs['Pack'].data.materials[0]=satin
    for ob in list(bpy.data.collections['V67_Concept'].objects)+list(bpy.data.collections[GROUP].objects):
        if ob.type in ('MESH','CURVE') and not ob.animation_data:
            register(ob,{2,3})


def housing():
    obs=bpy.data.objects
    shell_col=collection('Inside | exterior')
    scan_col=collection('Inside | transparent shell')
    surface=ghost('Inside | translucent enamel',(.145,.53,.78),.72,.065)
    outline=ghost('Inside | contour light',(.18,.69,1),2,.46)
    # Bring in the untouched lower panel, hatch and decal as a matched set.
    names=['Chest_Service_Hatch','Torso_Front_Lower','Dannebrog']
    for name in names:
        register(obs[name],{3})
    register(obs['Service_Hatch_Recess'],{1})
    with bpy.data.libraries.load(str(STUDIO),link=False) as (available, loaded):
        assert all(name in available.objects for name in names)
        loaded.objects=names.copy()
    for name,ob in zip(names,loaded.objects):
        ob.name='Shell | '+name
        shell_col.objects.link(ob)
    bpy.context.view_layer.update()
    for name,ob in zip(names,loaded.objects):
        if name!='Dannebrog':
            scan=ob.copy()
            scan.data=ob.data.copy()
            scan.name='Scan | '+name
            scan_col.objects.link(scan)
            for i in range(len(scan.data.materials)):
                scan.data.materials[i]=surface
            scan.visible_shadow=False
            register(scan,{2})
            verts=[ob.matrix_world@v.co for v in ob.data.vertices]
            assert len(verts)==81*129
            strips=[verts[::129],verts[128::129],verts[-129:]]
            if name=='Chest_Service_Hatch':
                strips.append(verts[:129])
            for line in strips:
                path=geo.curve('Scan | seam',line,.00043,outline,scan_col.name)
                register(path,{2})
        register(ob,{1})

def light_studio():
    scene=bpy.context.scene
    obs=bpy.data.objects
    cam=obs['V67_portrait']
    scene.camera=cam
    cam.location=(.60,-1.62,1.37)
    cam.rotation_euler=(Vector((-.040,-.04,1.353))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=70
    cam.data.dof.use_dof=False
    # Camera-only charcoal surround. Diffuse bounce from the original studio is retained.
    cove=obs['V66_Cove'].active_material
    tree=cove.node_tree
    out=tree.nodes['Material Output']
    mix=tree.nodes.new('ShaderNodeMixShader')
    eye=tree.nodes.new('ShaderNodeLightPath')
    matte=tree.nodes.new('ShaderNodeEmission')
    matte.inputs['Color'].default_value=(.014,.016,.02,1)
    tree.links.new(eye.outputs['Is Camera Ray'],mix.inputs[0])
    tree.links.new(out.inputs['Surface'].links[0].from_socket,mix.inputs[1])
    tree.links.new(matte.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],out.inputs[0])
    for ob in scene.objects:
        if ob.type=='LIGHT':
            ob.data.energy*=.68
    def panel(name,pos,to,watts,width,height,color):
        data=bpy.data.lights.new(name,'AREA')
        data.shape='RECTANGLE'
        data.size=width
        data.size_y=height
        data.color=color
        ob=obs.new(name,data)
        bpy.data.collections['Studio'].objects.link(ob)
        ob.location=pos
        ob.rotation_euler=(Vector(to)-ob.location).to_track_quat('-Z','Y').to_euler()
        data.energy=watts
        return ob
    # Flag off the two close-ups' small softboxes above the chest.
    glint=panel('Inside | lens reflection',(-.35,-.67,1.54),(0,-.08,1.31),.48,.33,.06,(.74,.90,1))
    glint.data.spread=.59
    panel('Inside | rim',(.42,.18,1.55),(0,0,1.26),7,.15,.65,(.69,.85,1))
    panel('Inside | key',(.23,-.52,1.18),(0,-.085,1.268),2.6,.12,.29,(1,.9,.78)).visible_glossy=False
    obs['Bay bounce'].data.energy=2.2
    scene.view_settings.exposure=-.08

def build():
    bpy.ops.wm.open_mainfile(filepath=str(CUT))
    scene=bpy.context.scene
    collection(GROUP)
    optics_and_board()
    housing()
    light_studio()
    scene.frame_start=1
    scene.frame_end=3
    for key,frame in FRAMES.items():
        scene.timeline_markers.new(key.upper(),frame=frame)
    scene.frame_set(3)
    scene['Purpose']='Visual concept. The shell is sectioned and the cooling assembly is shown displaced. No engineering validation.'
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=96
    scene.cycles.adaptive_min_samples=12
    scene.cycles.adaptive_threshold=.016
    scene.cycles.use_denoising=True
    scene.cycles.transparent_max_bounces=12
    scene.render.resolution_percentage=100
    scene.render.resolution_x=1500
    scene.render.resolution_y=1800
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_depth='16'
    scene.render.image_settings.color_mode='RGB'
    scene.render.use_persistent_data=True
    scene.render.filepath='//../../renders/final/inside/plate_'

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--views',default='board,xray,shell')
    parser.add_argument('--draft',action='store_true')
    parser.add_argument('--saved',action='store_true')
    parser.add_argument('--save',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert all(sha(f)==digest for f,digest in SOURCES.items())
    if args.saved:
        bpy.ops.wm.open_mainfile(filepath=str(DEST))
    else:
        build()
    if args.save:
        assert not args.saved
        bpy.ops.wm.save_as_mainfile(filepath=str(DEST))
    s=bpy.context.scene
    if args.draft:
        s.render.resolution_x=550
        s.render.resolution_y=660
        s.render.image_settings.color_depth='8'
        s.cycles.samples=9
        s.cycles.adaptive_min_samples=3
    folder=ROOT/('renders/previews/inside' if args.draft else 'renders/final/inside')
    folder.mkdir(exist_ok=True,parents=True)
    for name in filter(None,args.views.split(',')):
        s.frame_set(FRAMES[name])
        bpy.context.view_layer.update()
        for state,ob in [('shell','Shell | Chest_Service_Hatch'),('xray','Scan | Chest_Service_Hatch'),('board','Chest_Service_Hatch')]:
            assert bpy.data.objects[ob].hide_render == (state!=name),ob
        path=folder/('danskbot_'+name+'.png')
        s.render.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        record=dict(state=name,frame=s.frame_current,sha256=sha(path),scene=sha(DEST) if args.saved or args.save else None,
                    matrix=[list(row) for row in s.camera.matrix_world],lens=s.camera.data.lens,
                    size=[s.render.resolution_x,s.render.resolution_y],samples=s.cycles.samples)
        path.with_suffix('.json').write_text(json.dumps(record,indent=2))
    assert all(sha(f)==digest for f,digest in SOURCES.items())

if __name__=='__main__':
    main()

