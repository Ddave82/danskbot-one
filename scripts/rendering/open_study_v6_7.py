"""Separate illustrative cutaway for DanskBot. No kinematic or functional model."""
import sys
import math
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'scripts/modeling'))
import surface_geometry_v5 as geo

source=R/'blender/scenes/danskbot_studio_v6_7_1.blend'
bpy.ops.wm.open_mainfile(filepath=str(source))
s=bpy.context.scene
objects=bpy.data.objects
group='V67_Concept'
collection=bpy.data.collections.new(group)
s.collection.children.link(collection)
collection['purpose']='Illustrative cutaway. No verified functions or engineering.'
dark=geo.material('V67_Carbon',(.014,.014,.014),.37,.4)
silver=geo.material('V67_Milled',(.32,.31,.294),.32,.82)
alloy=geo.material('V67_Alloy',(.093,.093,.088),.27,.68)
copper=geo.material('V67_Copper',(.43,.11,.027),.34,.66)
glass=bpy.data.materials['DB_Optical_Glass']
def block(name, x,y,z,w,d,h,mat,r=2):
    vs=[(a*.001,b*.001,c*.001) for a,b,c in
        [(x+i*w/2,y+j*d/2,z+k*h/2) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]]
    fs=[(0,3,2,1),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
    ob=geo.objmesh(name,vs,fs,mat,group)
    bevel=ob.modifiers.new('Fillet','BEVEL')
    bevel.width=min(r,min(w,d,h)*.47)*.001
    bevel.segments=4
    ob.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return ob

# Lower front panel shown in cutaway only. Resample its original columns to
# retain the edge of the opening without touching the actual master.
lower=objects['Torso_Front_Lower']
pts=[v.co.copy() for v in lower.data.vertices]
assert len(pts)==81*129
for j in range(129):
    f=min(1,max(0,(abs(j-64)-26)/9))
    stop=.255+.745*f*f*(3-2*f)
    for i in range(81):
        u=i*stop
        k=min(79,int(u))
        lower.data.vertices[129*i+j].co=pts[129*k+j].lerp(pts[129*(k+1)+j],u-k)
lower.data.update()
objects['Service_Hatch_Recess'].hide_render=True
lid=objects['Chest_Service_Hatch']
pivot=Matrix.Translation((0,-.055,1.43))
lid.matrix_world=Matrix.Translation((0,-.026,.009))@pivot@Matrix.Rotation(math.radians(-48),4,'X')@pivot.inverted()@lid.matrix_world

block('Bay',0,-35,1250,186,54,300,dark,15)
block('Recess',0,-64,1252,161,9,276,alloy,4)
block('Central carrier',0,-70,1254,137,9,260,dark,4)
for side in [-1,1]:
    block('Support',side*64,-79,1254,7,9,252,silver)
    for z in [1140,1210,1280,1368]:
        geo.cylinder('Stud',(side*.064,-.085,z*.001),.0035,.003,alloy,(0,-1,0),group,.0006)
    for i in range(3):
        path=[]
        for j in range(81):
            t=j/80
            path.append((side*(.053+.008*math.sin(math.pi*t)+i*.0035),-.09-.006*math.sin(math.pi*t),1.173+t*.171))
        geo.curve('Loom',path,.0016,copper if i==1 else dark,group)
    for z in (1184,1261,1326):
        block('Clip',side*62,-96,z,18,8,7,alloy)
block('Sensor frame',0,-91,1340,114,34,41,alloy,9)
block('Sensor face',0,-110,1340,108,7,35,dark,3)
for i in [-1,0,1]:
    for radius,y,mat in [(12,-114,silver),(10.5,-115,alloy),(8,-116,glass),(5,-117,dark)]:
        geo.cylinder('Optic',(i*.033,y*.001,1.34),radius*.001,.003,mat,(0,-1,0),group,.0006)
block('Fin base',0,-85,1274,104,27,73,alloy,4)
for i in range(-10,11):
    block('Fin',4.8*i,-107,1274,2,31,66,silver,.65)
block('Pack rim',0,-89,1198,99,29,64,silver,5)
block('Pack',0,-102,1198,91,9,56,alloy,4)
block('Lower grille',0,-86,1140,92,18,41,dark)
for i in range(-3,4):
    block('Louvre',0,-96,1140+i*4.6,80,5,1.7,alloy,.6)
for side in [-1,1]:
    block('Flank',side*103,-46,1338,32,28,101,dark,8)
    for i in range(4):
        block('Return',side*99,-62,1314+i*14,22,6,6,alloy)
# Narrow front bounce inside the lifted shell, out of the visor reflections.
data=bpy.data.lights.new('Bay bounce','AREA')
data.energy=4.2
data.size=.32
fill=objects.new('Bay bounce',data)
collection.objects.link(fill)
fill.location=(.20,-.57,1.25)
fill.rotation_euler=(Vector((0,-.08,1.25))-fill.location).to_track_quat('-Z','Y').to_euler()
fill.visible_glossy=False
s.camera=objects['V67_portrait']
s.camera.location=(.73,-1.69,1.39)
s.camera.rotation_euler=(Vector((0,-.02,1.397))-s.camera.location).to_track_quat('-Z','Y').to_euler()
s.camera.data.lens=83
s['Status']='Cutaway illustration only | lower shell section omitted | no verified mechanics'
s.render.resolution_percentage=100
s.render.resolution_y=1280
s.render.resolution_x=1024
s.cycles.samples=56
s.cycles.adaptive_min_samples=10
s.render.filepath=str(R/'renders/previews/v6_7_1/danskbot_v6_7_open.png')
if '--draft' in sys.argv:
    s.render.resolution_percentage=45
    s.cycles.samples=8
    s.cycles.adaptive_min_samples=3
    s.render.filepath=str(R/'renders/previews/v6_7_review/open_draft.png')
else:
    bpy.ops.wm.save_as_mainfile(filepath=str(R/'blender/scenes/danskbot_cutaway_v6_7_1.blend'))
bpy.ops.render.render(write_still=True)
