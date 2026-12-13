import bpy,json
from pathlib import Path
R=Path(__file__).resolve().parents[2];bpy.ops.wm.open_mainfile(filepath=str(R/'blender/models/danskbot_master_v6_3.blend'))
for o in bpy.context.scene.objects:
 if any(s in o.name.lower() for s in ['neck','head','ear','sensor','camera_']):
  print(o.name,o.type,'loc',tuple(o.location),'dims',tuple(o.dimensions),'parent',o.parent.name if o.parent else None,'collections',[c.name for c in o.users_collection])
