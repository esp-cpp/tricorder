"""Blender 5.3. Check the new rear tray against installed cable, screw and PCB geometry."""

import math
import re
import sys
from pathlib import Path

import bpy as b
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "P3"))
import route

s = b.context.scene
O = b.data.objects
objs = [o for o in s.objects if o.type in ("MESH", "CURVE")]
keepers = [o for o in objs if "keeper" in o]
tray = O["P4D tray"]
cell = O["P4 pack gauge"]
gauge = O["Gauge"]
main = O["P4 main gauge"]
door = [o for o in objs if "flat_matrix" in o]
wires = [o for o in objs if "wire" in o]
assert len(wires) == 36 and len(keepers) == 4
graph = b.context.evaluated_depsgraph_get()
data = {}
for o in objs:
    ev = o.evaluated_get(graph)
    mesh = ev.to_mesh()
    data[o] = (
        [ev.matrix_world @ v.co for v in mesh.vertices],
        [ev.matrix_world.to_3x3() @ v.normal for v in mesh.vertices],
        [p.vertices[:] for p in mesh.polygons],
    )
    ev.to_mesh_clear()


def tree(o, offset=(0, 0, 0), inset=0, X=None):
    points, normals, polys = data[o]
    dx = Vector(offset)
    vertices = [p + dx - inset * n for p, n in zip(points, normals)]
    if X:
        vertices = [X @ v for v in vertices]
    return BVHTree.FromPolygons(vertices, polys)


stationary = {o: tree(o) for o in objs}
issues = set()


def check(o, mesh, targets, what):
    for t in targets:
        if o != t and mesh.overlap(stationary[t]):
            issues.add((what, o.name, t.name))


def report():
    print("CONFLICTS", len(issues), sorted(issues)[:22], flush=True)


for o in keepers + [O["P4D liner"]]:
    check(o, tree(o, inset=0.016), objs, "installed")
check(tray, tree(tray), wires, "cable/tray")
# Gauge, pack and keys go down before the PCB, independent of upper assembly.
lower = [tray, cell, O["Insulation"], O["P4D liner"], gauge, O["JST PH"], O["JST PH.001"]]
for o in keepers:
    for i in range(121):
        check(o, tree(o, (0, 0, 0.2 * i), 0.018), lower + keepers, "drop in")
for o in (gauge, cell):
    for i in range(121):
        check(o, tree(o, (0, 0, 0.2 * i), 0.018), [tray], "reservoir")
for i in range(121):
    check(main, tree(main, (0, 0, 0.2 * i), 0.018), keepers + lower, "PCB insertion")
print("CHECKED 7 axial paths x 121 steps", flush=True)
report()
# Use drill centres from the actual board, y inverted about the top edge.
board = (here.parent / "P3/Main/Tricorder.kicad_pcb").read_text()
pins = []
for record in board.split('(footprint "')[1:]:
    ref = record.split('"')[0]
    origin = re.search(r"\(at ([-.0-9]+) ([-.0-9]+)([^)]*)\)", record)
    if " thru_hole " not in record:
        continue
    assert origin[3] == "", ref
    for x, y in re.findall(r'\(pad "[^"]+" thru_hole \S+\s+\(at ([-.0-9]+) ([-.0-9]+)', record):
        pins.append(
            (ref, float(x) + float(origin[1]) - 130.48, 127.15 - float(origin[2]) - float(y))
        )
assert len(pins) == 68
landed = set()
for ref, x, y in pins:
    vs = [
        (x + 1.05 * math.cos(i * math.tau / 32), y + 1.05 * math.sin(i * math.tau / 32), z)
        for z in (0.02, -2.0)
        for i in range(32)
    ]
    mesh = BVHTree.FromPolygons(
        vs,
        [tuple(range(32)), tuple(range(32, 64))]
        + [(i, (i + 1) % 32, (i + 1) % 32 + 32, i + 32) for i in range(32)],
    )
    for t in keepers + lower + wires:
        if not mesh.overlap(stationary[t]):
            continue
        if ref in ("Tricorder:J6", "Tricorder:J7"):
            refdes = ref.split(":")[1]
            pin = 1 + round((x - (19.05 if refdes == "J6" else -25.4)) / 2.54)
            if t.name == refdes + " lead " + str(pin):
                landed.add(t.name)
                continue
        issues.add(("tail " + ref, str((round(x, 2), round(y, 2))), t.name))
print("Terminations", sorted(landed), flush=True)
assert len(landed) == 6
for lead in wires:
    if not lead.name.startswith(("J6 lead", "J7 lead")):
        continue
    dest = gauge if lead.name.startswith("J6") else O["JST PH.001"]
    check(lead, stationary[lead], [o for o in objs if o != dest], "fan-out")
print("CHECKED", len(pins), "through hole tail envelopes, diameter 2.10 projection 2.0", flush=True)
report()
# All new features are in the rear tray. Check against the installed hinge geometry
# and the full 35 mm flex span, including the open and closed stop angles.
pivot = Matrix.Translation((0, -59.96, 17.5))
for a in range(16, 181):
    path = route.run(a)
    foil = BVHTree.FromPolygons(
        [(x, p.real, p.imag) for p in path for x in (-2.55, 2.55)],
        [(i, i + 1, i + 3, i + 2) for i in range(0, 80, 2)],
        epsilon=0.15,
    )
    for o in [tray, *keepers, cell, O["P4D liner"]]:
        if foil.overlap(stationary[o]):
            issues.add(("flex", o.name, a))
    turn = pivot @ Matrix.Rotation(math.radians(16 - a), 4, "X") @ pivot.inverted()
    for o in door:
        if min((turn @ o.matrix_world @ Vector(v)).z for v in o.bound_box) > 12.1:
            continue
        check(o, tree(o, X=turn), [tray, *keepers, cell], "swing")
print("CHECKED 165 hinge and live flex poses", flush=True)
report()
assert not issues
