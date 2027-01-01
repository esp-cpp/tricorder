"""Shared Blender tools for the compact tray and its printable test sections."""

from pathlib import Path

import bmesh
import bpy as b
from mathutils import Matrix

O = b.data.objects
out = Path(__file__).resolve().parent / "print"
out.mkdir(exist_ok=True)
mat = b.data.materials.get("P4D keeper") or b.data.materials.new("P4D keeper")
mat.diffuse_color = (0.86, 0.31, 0.055, 1)


def activate(o):
    b.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    b.context.view_layer.objects.active = o


def merge(o, tool, op="UNION"):
    activate(o)
    mod = o.modifiers.new("Combine", "BOOLEAN")
    mod.operation = op
    mod.solver = "EXACT"
    mod.object = tool
    b.ops.object.modifier_apply(modifier=mod.name)
    O.remove(tool, do_unlink=True)
    return o


def solid(name, xyz, dims, r=0.15):
    b.ops.mesh.primitive_cube_add(size=1, location=xyz)
    o = b.context.object
    o.name = name
    o.dimensions = dims
    b.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if r:
        mod = o.modifiers.new("Edge", "BEVEL")
        mod.width = r
        mod.segments = 3
        b.ops.object.modifier_apply(modifier=mod.name)
    o.data.materials.append(mat)
    return o


def rib(o, x, y, z, w, d, h, r=0.15):
    return merge(o, solid("Web", (x, y, z), (w, d, h), r))


def export(o, axis=None):
    activate(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.00001)
    bm.normal_update()
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges), o.name
    print("SOLID", o.name, "cc", round(bm.calc_volume(signed=True) / 1000, 3), flush=True)
    assert bm.calc_volume(signed=True) > 0
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    b.context.view_layer.update()
    old = o.matrix_world.copy()
    if axis:
        o.matrix_world = Matrix.Rotation(axis[1], 4, axis[0]) @ old
        b.context.view_layer.update()
    b.ops.wm.stl_export(filepath=str(out / (o.name + ".stl")), export_selected_objects=True)
    o.matrix_world = old
