"""Reference-aligned interactive work copy; does not modify model geometry."""
import bpy,math
from pathlib import Path
from mathutils import Quaternion
ROOT=Path(__file__).resolve().parents[2]
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blender/models/danskbot_master_v6_1_archive.blend'))
col=bpy.data.collections.new('V6_2_Reference_Guides');bpy.context.scene.collection.children.link(col)
im=bpy.data.images.load(str(ROOT/'assets/reference/danskbot_design_sheet.png'),check_existing=True)
# 614 reference pixels span the concept height; no claim of CAD scale.
scale=1.75/614;width=1448*scale;zc=.012+(742-543)*scale
for name,location,rotation in [('Reference_Front',((724-194)*scale,.22,zc),(math.pi/2,0,0)),
 ('Reference_Side',(-.27,(724-473)*scale,zc),(math.pi/2,0,math.pi/2)),
 ('Reference_Back',((760-724)*scale,-.22,zc),(math.pi/2,0,math.pi))]:
 ob=bpy.data.objects.new(name,None);col.objects.link(ob);ob.empty_display_type='IMAGE';ob.data=im
 ob.empty_display_size=width;ob.location=location;ob.rotation_euler=rotation
 ob.empty_image_depth='BACK';ob.color[3]=.5;ob.use_empty_image_alpha=True
 ob.show_empty_image_orthographic=True;ob.show_empty_image_perspective=False
 ob.show_empty_image_only_axis_aligned=True;ob.hide_render=True
 ob['reference_status']='Original master sheet; approximate height alignment, not a measured CAD blueprint'
for ob in bpy.data.collections['Studio'].objects:ob.hide_set(True)
for ob in bpy.context.scene.objects:ob.select_set(False)
ob=bpy.data.objects['Shoulder_Cap_R'];ob.select_set(True);bpy.context.view_layer.objects.active=ob
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   r=area.spaces.active.region_3d;r.view_location=(.17,0,1.35);r.view_distance=.62
   r.view_rotation=Quaternion((math.sqrt(.5),math.sqrt(.5),0,0));r.view_perspective='ORTHO'
   area.spaces.active.shading.color_type='MATERIAL'
   area.spaces.active.overlay.show_floor=False
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/scenes/danskbot_v6_2_edit_session.blend'))
print('V6_2_UI_WORK_COPY_READY')
