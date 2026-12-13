import bpy,json,bmesh
from pathlib import Path
R=Path(__file__).resolve().parents[2]
bpy.ops.wm.open_mainfile(filepath=str(R/'blender/models/danskbot_master_v6_2.blend'))
for n in ['Head_Crown','Black_Visor','Head_Ceramic_Shell','Sensor_Brow_Inlay']:
 o=bpy.data.objects[n];bm=bmesh.new();bm.from_mesh(o.data)
 print(n,len(o.data.vertices), 'boundary',sum(e.is_boundary for e in bm.edges),'mods',[(m.name,m.type,getattr(m,'thickness',None)) for m in o.modifiers],'mats',[m.name for m in o.data.materials], 'matrix',list(o.location));bm.free()
 for m in o.data.materials:
  b=m.node_tree.nodes.get('Principled BSDF');print(m.name,tuple(b.inputs['Base Color'].default_value),b.inputs['Roughness'].default_value)
