"""Geometriehilfen für Revision 5; ohne Szenenaufbau oder Dateizugriffe."""

import math

import bpy

from mathutils import Vector

def material(name, color, roughness, metallic=0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    n = m.node_tree.nodes.get('Principled BSDF')
    n.inputs['Base Color'].default_value = (*color, 1)
    n.inputs['Roughness'].default_value = roughness
    n.inputs['Metallic'].default_value = metallic
    n.inputs['Coat Weight'].default_value = 0
    return m

def objmesh(name, vertices, faces, mat, group):
    me = bpy.data.meshes.new(name + '_Mesh')
    me.from_pydata(vertices, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.data.collections[group].objects.link(ob)
    me.materials.append(mat)
    for poly in me.polygons:
        poly.use_smooth = True
    return ob

def split_surface(vertices, faces, kinds, components):
    """Shared surface normals preserve curvature across material boundaries."""
    me = bpy.data.meshes.new('Continuous_surface')
    me.from_pydata(vertices, [], faces)
    me.update()
    for poly in me.polygons:
        poly.use_smooth = True
    normals = [tuple(v.normal) for v in me.vertices]
    result = {}
    for kind, name, mat, group in components:
        chosen = [f for f, k in zip(faces, kinds) if k == kind]
        ids = sorted({i for f in chosen for i in f})
        remap = {old: new for new, old in enumerate(ids)}
        ob = objmesh(name, [vertices[i] for i in ids], [tuple((remap[i] for i in f)) for f in chosen], mat, group)
        ob.data.normals_split_custom_set_from_vertices([normals[i] for i in ids])
        result[kind] = ob
    bpy.data.meshes.remove(me)
    return result

def interpolate(rows, t):
    t = max(rows[0][0], min(rows[-1][0], t))
    i = next((i for i in range(len(rows) - 1) if t <= rows[i + 1][0]), len(rows) - 2)
    x0, x1 = (rows[i][0], rows[i + 1][0])
    u = (t - x0) / (x1 - x0)
    out = []
    for c in range(1, len(rows[0])):
        lo, hi = (max(0, i - 1), min(len(rows) - 1, i + 2))
        m0 = (rows[i + 1][c] - rows[lo][c]) / (rows[i + 1][0] - rows[lo][0])
        m1 = (rows[hi][c] - rows[i][c]) / (rows[hi][0] - rows[i][0])
        out.append((2 * u ** 3 - 3 * u * u + 1) * rows[i][c] + (u ** 3 - 2 * u * u + u) * (x1 - x0) * m0 + (-2 * u ** 3 + 3 * u * u) * rows[i + 1][c] + (u ** 3 - u * u) * (x1 - x0) * m1)
    return out

head_rows = [(0, 1.509, 0.008, -0.091, -0.079, 0.85), (0.07, 1.521, 0.052, -0.125, -0.025, 0.95), (0.14, 1.539, 0.078, -0.143, 0.038, 1.03), (0.2, 1.555, 0.092, -0.153, 0.073, 1.1), (0.38, 1.599, 0.108, -0.158, 0.107, 1.2), (0.57, 1.646, 0.111, -0.149, 0.119, 1.23), (0.74, 1.686, 0.102, -0.126, 0.111, 1.17), (0.8, 1.701, 0.093, -0.111, 0.102, 1.1), (0.88, 1.723, 0.073, -0.081, 0.081, 1.02), (0.95, 1.741, 0.043, -0.042, 0.051, 0.95), (1, 1.75, 0.0004, 0.004, 0.005, 0.9)]

def head_point(u, theta):
    z, width, front, back, _ = interpolate(head_rows, u)
    dome_factor = 1
    if u >= 0.8:
        t = (u - 0.8) / 0.2
        phi = 0.4 + t * (math.pi / 2 - 0.4)
        dome_factor = max(1e-05, math.cos(phi) / math.cos(0.4))
        width = 0.093 * dome_factor
        front, back = (-0.0045 - 0.1065 * dome_factor, -0.0045 + 0.1065 * dome_factor)
        z = 1.701 + 0.049 * (math.sin(phi) - math.sin(0.4)) / (1 - math.sin(0.4))
        dome_factor = 1 - (3 * t * t - 2 * t * t * t)
    z -= 0.02 * math.sin(theta) ** 2 * math.exp(-((u - 0.8) / 0.15) ** 2) * dome_factor
    z -= 0.004 * math.cos(theta) ** 2 * math.exp(-((u - 0.2) / 0.07) ** 2)
    return Vector((width * math.sin(theta), (front + back) / 2 - (back - front) / 2 * math.cos(theta), z))

def curve(name, points, radius, mat, group, cyclic=False):
    data = bpy.data.curves.new(name, 'CURVE')
    data.dimensions = '3D'
    data.bevel_depth = radius
    data.bevel_resolution = 3
    sp = data.splines.new('POLY')
    sp.points.add(len(points) - 1)
    for b, pos in zip(sp.points, points):
        b.co = (*pos, 1)
    sp.use_cyclic_u = cyclic
    ob = bpy.data.objects.new(name, data)
    bpy.data.collections[group].objects.link(ob)
    data.materials.append(mat)
    return ob

def cylinder(name, point, radius, depth, mat, normal, group, edge=0.0005):
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=radius, depth=depth, location=point)
    ob = bpy.context.object
    ob.name = name
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    bpy.data.collections[group].objects.link(ob)
    ob.rotation_euler = Vector(normal).to_track_quat('Z', 'Y').to_euler()
    ob.data.materials.append(mat)
    for poly in ob.data.polygons:
        poly.use_smooth = True
    mod = ob.modifiers.new('Edge radius', 'BEVEL')
    mod.width = edge
    mod.segments = 3
    ob.modifiers.new('Face normals', 'WEIGHTED_NORMAL')
    return ob

torso_rows = [(1.047, 0.084, -0.076, 0.062), (1.07, 0.098, -0.094, 0.072), (1.14, 0.116, -0.113, 0.083), (1.23, 0.143, -0.141, 0.095), (1.31, 0.162, -0.154, 0.101), (1.36, 0.166, -0.145, 0.098), (1.4, 0.145, -0.113, 0.083), (1.43, 0.075, -0.062, 0.06), (1.438, 0.051, -0.048, 0.047)]
