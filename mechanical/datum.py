"""Restore unrotated manufacturing coordinates from the assembled Blender scene."""
import bpy
from mathutils import Matrix

def restore():
    for o in bpy.context.scene.objects:
        if "flat_matrix" in o:
            v = list(o["flat_matrix"])
            o.matrix_world = Matrix([v[i:i+4] for i in range(0,16,4)])
    bpy.context.view_layer.update()
