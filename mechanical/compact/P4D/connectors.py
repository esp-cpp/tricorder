"""Exercise P3 connector generation in a fresh Blender process, without writing files."""

import sys
from pathlib import Path

import bmesh
import bpy as b

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent / "P3")]
import route
from solids import merge, solid


def box(name, center, dimensions, finish, radius=0):
    obj = solid(name, center, dimensions, radius)
    obj.data.materials[0] = b.data.materials.get(finish) or b.data.materials.new(finish)
    return obj


def check():
    main, door, shoes = [], [], []
    route.install(main, door, shoes.append, box=box, boolean=merge)
    b.context.view_layer.update()
    assert len(main) == len(door) == 8 and len(shoes) == 2
    for group, shoe, length in zip((main, door), shoes, (5.24, 5.36)):
        assert shoe in group
        for actual, expected in zip(shoe.dimensions, (7, length, 2.9)):
            assert abs(actual - expected) < 0.001, (shoe.name, shoe.dimensions)
        for part in group:
            mesh = bmesh.new()
            mesh.from_mesh(part.data)
            assert mesh.calc_volume() > 0 and all(e.is_manifold for e in mesh.edges), part.name
            mesh.free()
        print(shoe.name, tuple(round(v, 2) for v in shoe.dimensions))


if __name__ == "__main__":
    check()
