"""Produktfoto-Studie aus dem aktuellen Master, ohne dessen Geometrie zu verändern.
Blender -b --python-exit-code 1 -P scripts/rendering/render_production_study.py -- [--draft]
"""
from pathlib import Path
import sys, math
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parents[2]
draft='--draft' in sys.argv
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blender/models/danskbot_master.blend'))
s=bpy.context.scene
# Replace the inspection studio with a separately saved photographic setup.
for o in list(bpy.data.collections['Studio'].objects):bpy.data.objects.remove(o,do_unlink=True)
studio=bpy.data.collections['Studio']
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,loc,target,power,width,height,color=(1,1,1)):
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='RECTANGLE';d.size=width;d.size_y=height;d.color=color
    o=bpy.data.objects.new(name,d);studio.objects.link(o);o.location=loc;aim(o,target);return o
# Refine surface response with physically small microstructure, no painted shadows.
def bsdf(name,color,roughness,metallic=0,coat=0):
    m=bpy.data.materials[name];n=m.node_tree.nodes.get('Principled BSDF')
    n.inputs['Base Color'].default_value=(*color,1);n.inputs['Roughness'].default_value=roughness;n.inputs['Metallic'].default_value=metallic;n.inputs['Coat Weight'].default_value=coat
    return m,n
m,n=bsdf('DB_White_Ceramic',(.58,.55,.50),.32,.02,.08)
noise=m.node_tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=2400;noise.inputs['Detail'].default_value=2
bump=m.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.15;bump.inputs['Distance'].default_value=.00004
m.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);m.node_tree.links.new(bump.outputs['Normal'],n.inputs['Normal'])
bsdf('DB_Graphite',(.012,.016,.019),.32,.20,.12)
m,n=bsdf('DB_Brushed_Metal',(.16,.18,.20),.28,.85)
if 'Anisotropic IOR Level' in n.inputs:n.inputs['Anisotropic IOR Level'].default_value=.35
bsdf('DB_Crown_Satin',(.055,.06,.065),.29,.25,.08)
m,n=bsdf('DB_Visor_Glass',(.001,.0015,.002),.12,0,.12)
n.inputs['IOR'].default_value=1.45;n.inputs['Specular IOR Level'].default_value=.30
bsdf('DB_Dannebrog_Red',(.42,.003,.012),.31)
bsdf('DB_Dannebrog_White',(.8,.79,.75),.31)
# Extra evaluated subdivision and mild fairing remove pinched specular highlights.
for obj in s.objects:
    if obj.type=='MESH' and any(m.type=='SUBSURF' for m in obj.modifiers):
        for mod in obj.modifiers:
            if mod.type=='SUBSURF':mod.render_levels=3;mod.levels=3
        fair=obj.modifiers.new('Production surface fairing','SMOOTH');fair.factor=.45;fair.iterations=5
# Floor touches the evaluated soles rather than leaving a light gap.
dg=bpy.context.evaluated_depsgraph_get()
low=[]
for o in bpy.data.collections['Feet'].objects:
    if o.name.startswith('Foot_Sole'):
        ev=o.evaluated_get(dg);me=ev.to_mesh();low.extend((ev.matrix_world @ v.co).z for v in me.vertices);ev.to_mesh_clear()
ground=min(low)+.0001
# Wide curved cyclorama, radius 2 m; never a hard horizon line.
profile=[(-12,ground),(1.4,ground)]
for i in range(1,65):
    a=(math.pi/2)*i/64;profile.append((1.4+2*math.sin(a),ground+2*(1-math.cos(a))))
profile.append((3.4,7))
v=[(x,y,z) for x in [-10,10] for y,z in profile];N=len(profile)
f=[(j,N+j,N+j+1,j+1) for j in range(N-1)]
me=bpy.data.meshes.new('Cyclorama');me.from_pydata(v,[],f);me.update()
o=bpy.data.objects.new('Cyclorama',me);studio.objects.link(o)
mat=bpy.data.materials.new('DB_Production_Backdrop');mat.use_nodes=True
node=mat.node_tree.nodes['Principled BSDF'];node.inputs['Base Color'].default_value=(.74,.72,.69,1);node.inputs['Roughness'].default_value=.8
me.materials.append(mat)
for p in me.polygons:p.use_smooth=True
world=bpy.data.worlds.new('DB_Production_World');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.62,.7,1);world.node_tree.nodes['Background'].inputs[1].default_value=.13;s.world=world
area('Key_Softbox',(-1.5,-2.2,2.6),(0,0,1.1),190,1.25,2.3,(1,.94,.87))
area('Fill_Card',(2.0,-.8,1.6),(0,0,1.0),65,1.6,2.4,(.86,.93,1))
area('Edge_Strip',(1.2,1.2,2.4),(0,0,1.2),210,.6,2.4)
area('Top_Softbox',(-.3,.1,3.3),(0,0,.8),75,1.7,1.2)
area('Backdrop_Wash',(0,1.0,3.4),(0,3.4,1.8),550,3.8,2.8)
d=bpy.data.cameras.new('Production_Camera');cam=bpy.data.objects.new('Production_Camera',d);studio.objects.link(cam)
cam.location=(2.4,-4.7,1.64);aim(cam,(0,-.01,.88));d.type='PERSP';d.lens=110;d.sensor_width=36
s.camera=cam;d.dof.use_dof=False
s.render.resolution_x=900 if draft else 2400;s.render.resolution_y=1200 if draft else 3200
# Fit the entire actual model into the frame with reliable margins.
bpy.context.view_layer.update()
model_objects=[o for o in s.objects if o.type in {'MESH','CURVE'} and o.name!='Cyclorama']
for iteration in range(3):
    projected=[world_to_camera_view(s,cam,o.matrix_world @ Vector(corner)) for o in model_objects for corner in o.bound_box]
    dx=max(abs(p.x-.5) for p in projected);dy=max(abs(p.y-.5) for p in projected)
    factor=min(.42/dx,.43/dy)
    d.lens*=min(1,factor)
    bpy.context.view_layer.update()

s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=32 if draft else 192;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.02 if draft else .007;s.cycles.adaptive_min_samples=16 if draft else 32;s.cycles.use_denoising=True
s.cycles.max_bounces=10;s.cycles.diffuse_bounces=4;s.cycles.glossy_bounces=5
s.render.resolution_x=900 if draft else 2400;s.render.resolution_y=1200 if draft else 3200;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8' if draft else '16'
s.view_settings.view_transform='AgX';s.view_settings.exposure=0
try:s.view_settings.look='AgX - Medium High Contrast'
except TypeError:pass
s.render.film_transparent=False
s.render.filepath=str(ROOT/('renders/previews/danskbot_production_lighting_test.png' if draft else 'renders/final/danskbot_production_study.png'))
s['Status']='Production-Look-Studie des aktuellen Modells; keine finale Designfreigabe'
if not draft:bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/scenes/danskbot_production_study.blend'))
bpy.ops.render.render(write_still=True)
print('PRODUCTION_STUDY_SAVED',s.render.filepath,flush=True)
