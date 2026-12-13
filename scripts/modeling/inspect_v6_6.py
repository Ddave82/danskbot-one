import bpy
from pathlib import Path
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=str(Path(__file__).resolve().parents[2]/'blender/models/danskbot_master_v6_5.blend'))
for o in bpy.context.scene.objects:
    if o.type in {'MESH','CURVE'} and (o.name.endswith('_R') or o.name in ['Chest_Service_Hatch','Black_Visor','Torso_Front_Lower','Head_Ceramic_Shell','Chest_Light_1','Dannebrog','Studio_Floor']):
        pts=[o.matrix_world@Vector(v) for v in o.bound_box]
        print(o.name,[(round(min(x[i] for x in pts)*1000),round(max(x[i] for x in pts)*1000)) for i in range(3)],o.active_material.name if o.active_material else '-')
