import bpy,json
from pathlib import Path
root=Path(__file__).resolve().parents[2]
bpy.ops.wm.open_mainfile(filepath=str(root/'blender/models/danskbot_master_v6_1.blend'))
names=['Shoulder_Cap_R','Shoulder_Underlay_R','Waist_Flexure','Pelvis_Front_Panel','Pelvis_Side_R','Pelvis_Frame','Hip_R']
d={n:{'verts':[list(v.co) for v in bpy.data.objects[n].data.vertices], 'world':[list(bpy.data.objects[n].matrix_world@v.co) for v in bpy.data.objects[n].data.vertices], 'faces':[list(p.vertices) for p in bpy.data.objects[n].data.polygons], 'matrix':[list(r) for r in bpy.data.objects[n].matrix_world]} for n in names}
bpy.ops.wm.open_mainfile(filepath=str(root/'blender/scenes/danskbot_v6_2_edit_session.blend'))
d['interactive_delta']=[(v.index,[v.co[i]-d['Shoulder_Cap_R']['verts'][v.index][i] for i in range(3)]) for v in bpy.data.objects['Shoulder_Cap_R'].data.vertices if sum(abs(v.co[i]-d['Shoulder_Cap_R']['verts'][v.index][i]) for i in range(3))>1e-7]
(root/'docs/v6_2_mesh_inspection.json').write_text(json.dumps(d,indent=2))
print('INTERACTIVE',d['interactive_delta']); print('WAIST',len(d['Waist_Flexure']['verts']),d['Waist_Flexure']['world'][0:26])
