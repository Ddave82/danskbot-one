"""Prüft Dateiintegrität und gezielt die Grenzen der Kopf-/Brustrevision."""
from pathlib import Path
import hashlib
import json
import struct

import bpy

ROOT = Path(__file__).resolve().parents[2]


def limb_geometry():
    result = {}
    for group in ['Arms', 'Hands', 'Legs', 'Feet']:
        for ob in bpy.data.collections[group].objects:
            if ob.type == 'MESH':
                coords = [tuple(round(x, 7) for x in ob.matrix_world @ v.co) for v in ob.data.vertices]
                faces = [tuple(p.vertices) for p in ob.data.polygons]
                result[ob.name] = hashlib.sha256(repr((coords, faces)).encode()).hexdigest()
    return result


bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blender/models/danskbot_master_v3.blend'))
original = limb_geometry()
old_front = min((bpy.data.objects['Chest_Cover'].matrix_world @ v.co).y for v in bpy.data.objects['Chest_Cover'].data.vertices)
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blender/models/danskbot_master.blend'))
assert original == limb_geometry(), 'Geometrie der Gliedmaßen wurde unbeabsichtigt geändert'
lid = bpy.data.objects['Chest_Service_Hatch']
assert bpy.data.objects['Dannebrog'].parent == lid
assert any(m.type == 'SOLIDIFY' for m in lid.modifiers)
assert bpy.data.objects.get('Service_Hatch_Shadow_Gap')
assert len([o for o in bpy.data.objects if o.name.startswith('Camera_Lens_')]) == 3
new_front = min(v.co.y for v in lid.data.vertices)
assert new_front < old_front - .015, 'Neue Brustschale besitzt keine größere Wölbung'
shell = bpy.data.objects['Head_Ceramic_Shell']
chin = min(v.co.z for v in shell.data.vertices if v.co.y < -.07)
rear = min(v.co.z for v in shell.data.vertices if v.co.y > .04)
assert rear > chin + .025, 'Hintere Kieferunterkante steigt nicht an'

images = []
for view in ['head_34', 'head_front', 'head_side', 'head_back', 'bust', 'chest_side']:
    path = ROOT/f'renders/previews/danskbot_v4_{view}.png'
    data = path.read_bytes()
    assert data[:8] == b'\x89PNG\r\n\x1a\n'
    size = struct.unpack('>II', data[16:24])
    assert size == (1400, 1400), (view, size)
    images.append(view)
result = {
    'blender': bpy.app.version_string,
    'unchanged_limb_meshes': len(original),
    'flag_parented_to_service_lid': True,
    'chest_front_extension_m': round(old_front-new_front, 4),
    'rear_jaw_rise_m': round(rear-chin, 4),
    'images_1400_square': images,
    'visual_approval': 'pending',
}
(ROOT/'renders/previews/validation_v4.json').write_text(json.dumps(result, indent=2)+'\n')
print('VALIDATED', json.dumps(result))
