import bpy,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parents[2]
bpy.ops.wm.open_mainfile(filepath=str(R/'blender/models/danskbot_master_v6_4.blend'))
for name in ['Head_Crown','Head_Ceramic_Shell']:
 o=bpy.data.objects[name];m=o.data;N=len(m.vertices)//2
 fs=[tuple(f.vertices) for f in m.polygons if all(i<N for i in f.vertices)]
 vs=[o.matrix_world@v.co for v in m.vertices[:N]]
 t=BVHTree.FromPolygons(vs,fs)
 pairs=[(a,b) for a,b in t.overlap(t) if a<b and not set(fs[a]).intersection(fs[b])]
 zs=[sum(vs[i].z for i in fs[a])/len(fs[a]) for a,b in pairs]
 print(json.dumps({'name':name,'vertices':len(m.vertices),'polygons':len(m.polygons),'modifiers':[(m.name,m.type) for m in o.modifiers],'nonadjacent_outer_intersections':len(pairs),'z_range':(min(zs),max(zs)) if zs else None}),flush=True)
