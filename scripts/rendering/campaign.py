"""Launch stills and camera orbit. Run in Blender 4.5 from the project root."""
import argparse
import hashlib
import json
from math import sin, cos, radians
from pathlib import Path
import sys
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'blender/scenes/danskbot_studio_v6_7_1.blend'
SIGNATURE = '2ee3e8f847f61bf4f94bd888b3d548c9249d78459e4d56866b3dcbfddd65150d'
N = 45

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def point(ob, target):
    ob.rotation_euler = (Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()

def light(name, pos, target, power, w, h, color=(1,1,1), glossy=True):
    data = bpy.data.lights.new(name, 'AREA')
    data.shape = 'RECTANGLE'
    data.energy, data.size, data.size_y, data.color = power, w, h, color
    ob = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(ob)
    ob.location, ob.visible_glossy = pos, glossy
    point(ob, target)
    return ob

def camera(s, angle, distance, height, look, lens):
    a = radians(angle)
    c = s.camera
    c.location = (sin(a)*distance, -cos(a)*distance, height)
    c.data.lens = lens
    point(c, (0,-.013,look))

def studio(s, kind):
    obs = bpy.data.objects
    obs['V66_Cove'].hide_render = True
    obs['Cove'].hide_render = True
    s.render.film_transparent = True
    obs['Soft return'].location = (1.55,-.84,2.38)
    point(obs['Soft return'],(0,0,1.58))
    obs['Soft return'].data.energy = 23
    obs['Edge'].data.energy = 48
    obs['North window'].data.energy = 172
    obs['Pearl bounce'].data.energy = 20
    # Long diffusers and a far-side kicker draw the visor curve.
    light('Strip',(-1.35,-1.23,1.81),(0,0,1.55),6,.105,1.65,(.84,.91,1))
    light('Above',(-.48,-.41,2.7),(0,0,1.51),5,.8,.42,(1,.97,.94))
    light('Rim cool',(.26,.65,1.78),(0,0,1.56),10,.12,.8,(.78,.87,1))
    if kind == 'launch':
        camera(s, 32, 1.47, 1.525, 1.504, 104)
        light('Chin fill',(.45,-1.30,1.10),(0,0,1.53),33,1.44,.85,(1,.965,.94),False)
        obs['Above'].visible_glossy = False
    else:
        for ob in s.objects:
            if ob.type=='LIGHT':
                ob.data.energy *= .32
        s.world.node_tree.nodes['Background'].inputs[1].default_value = .035
        light('Silver edge',(-.64,.28,1.73),(0,0,1.59),19,.12,1,(.78,.88,1))
        light('Gold edge',(.35,.52,1.69),(0,0,1.61),22,.11,.95,(1,.78,.57))
        obs['Strip'].visible_glossy = False
        light('Lens return',(.44,-.89,1.74),(0,0,1.63),1.4,.09,.75,(.9,.97,1))
        s.render.film_transparent = False
        tree = s.world.node_tree
        mix = tree.nodes.new('ShaderNodeMixShader')
        ray = tree.nodes.new('ShaderNodeLightPath')
        bg = tree.nodes.new('ShaderNodeBackground')
        bg.inputs[0].default_value=(.011,.012,.014,1)
        output=next(n for n in tree.nodes if n.type=='OUTPUT_WORLD')
        tree.links.new(ray.outputs['Is Camera Ray'],mix.inputs[0])
        tree.links.new(output.inputs[0].links[0].from_socket,mix.inputs[1])
        tree.links.new(bg.outputs[0],mix.inputs[2])
        tree.links.new(mix.outputs[0],output.inputs[0])
        s.frame_start, s.frame_end = 1, N
        for i in range(N):
            t=i/(N-1)
            camera(s, -6+96*t, 1.53-.20*t, 1.66-.08*t, 1.597+.007*t, 136+12*t)
            s.camera.keyframe_insert('location',frame=i+1)
            s.camera.keyframe_insert('rotation_euler',frame=i+1)
            s.camera.data.keyframe_insert('lens',frame=i+1)

def run(kind, args):
    bpy.ops.wm.open_mainfile(filepath=str(BASE))
    scene = bpy.context.scene
    if kind=='home':
        sys.path.insert(0,str(ROOT/'scripts/rendering'))
        import atelier
        atelier.build(scene,light,point)
    else:
        studio(scene,kind)
    orbit = kind=='orbit'
    suffix = 'webp' if orbit else 'png'
    folder=ROOT/('renders/previews' if args.draft else 'renders/final')/'campaign'
    folder.mkdir(exist_ok=True,parents=True)
    s=scene.render
    s.resolution_x,s.resolution_y={'launch':(2048,2048),'orbit':(960,960),'home':(2560,1440)}[kind]
    s.resolution_percentage=100
    s.image_settings.file_format=suffix.upper()
    s.image_settings.color_mode='RGBA' if kind=='launch' else 'RGB'
    if orbit:
        s.image_settings.quality=94
    else:
        s.image_settings.color_depth='16'
    scene.cycles.samples={'launch':84,'home':100,'orbit':13}[kind]
    scene.cycles.adaptive_min_samples=4 if orbit else 12
    scene.cycles.adaptive_threshold=.026 if orbit else .014
    scene.cycles.use_denoising=True
    scene.cycles.use_animated_seed=False
    s.use_persistent_data=True
    s.filepath='//../../renders/final/campaign/'+kind
    scene.frame_set(1)
    if args.save:
        bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/scenes'/('danskbot_campaign_'+kind+'.blend')))
    if args.draft:
        s.resolution_percentage=50 if orbit else 25
        scene.cycles.samples=6
        scene.cycles.adaptive_min_samples=3
        if not orbit:
            s.image_settings.color_depth='8'
    frames=([0,22,44] if args.draft else range(N)) if orbit else [0]
    for i in frames:
        scene.frame_set(i+1)
        bpy.context.view_layer.update()
        name=(kind+f'-{i:02d}' if orbit else kind)+'.'+suffix
        target=folder/name
        info=target.with_suffix('.json')
        if args.resume and target.exists() and info.exists() and json.loads(info.read_text())['sha256']==sha(target):
            continue
        s.filepath=str(target)
        assert 'FINISHED' in bpy.ops.render.render(write_still=True)
        info.write_text(json.dumps(dict(file=name, sha256=sha(target), base=SIGNATURE,
            frame=i+1,samples=scene.cycles.samples,lens=scene.camera.data.lens,
            matrix=[list(row) for row in scene.camera.matrix_world]),indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--views',default='launch,orbit,home')
    for flag in ('draft','save','resume'):
        parser.add_argument('--'+flag,action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert sha(BASE)==SIGNATURE
    for kind in args.views.split(','):
        run(kind,args)
    assert sha(BASE)==SIGNATURE
