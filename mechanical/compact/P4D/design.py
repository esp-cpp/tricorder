"""P4D. Run Blender with P4C.blend, the last released fit assembly, as input.
All dimensions are mm. Only the lower tray and removable keepers change.
"""

import sys
from pathlib import Path

import bpy as b
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
from solids import activate, export, mat, rib, solid

here = Path(__file__).resolve().parent
prev = here.parent / "P4C"
s = b.context.scene
assert Path(b.data.filepath).resolve() == (prev / "P4C.blend").resolve()
s.name = "P4D | Lower chassis"
out = here / "print"
out.mkdir(exist_ok=True)
b.context.preferences.filepaths.save_version = 0
O = b.data.objects
tray = O["P4 tray"]
tray.name = "P4D tray"
gauge = O["Gauge"]
cell = O["P4 pack gauge"]
carrier = O["P4 main gauge"]
# Two identical drop-in U bridges. The seats rest on existing fences, not on the pack.
# 1.0 mm air gap over the insulating sheet. Print each bridge on its long edge.
bars = []
for i, y in enumerate((-34.0, -5.0)):
    half = [
        (18.8, -0.9),
        (19.4, -0.3),
        (23.5, -0.3),
        (23.5, -10.5),
        (21.9, -10.5),
        (21.9, -7.5),
        (19.2, -7.5),
        (19.2, -3.4),
        (18.4, -2.6),
    ]
    profile = half + [(-x, z) for x, z in reversed(half)]
    count = len(profile)
    mesh = b.data.meshes.new("Saddle section")
    mesh.from_pydata(
        [(x, j, z) for j in (-2.6, 2.6) for x, z in profile],
        [],
        [list(reversed(range(count))), list(range(count, count * 2))]
        + [(i, (i + 1) % count, count + (i + 1) % count, count + i) for i in range(count)],
    )
    bridge = O.new("P4D battery bridge", mesh)
    s.collection.objects.link(bridge)
    bridge.location.y = y
    activate(bridge)
    bridge.data.materials.append(mat)
    mod = bridge.modifiers.new("Break edges", "BEVEL")
    mod.width = 0.16
    mod.segments = 3
    b.ops.object.modifier_apply(modifier=mod.name)
    for sign in (-1, 1):
        x = sign * 20.5
        for dy in (-3.95, 3.95):
            rib(tray, x, y + dy, -7.15, 2.48, 1.9, 6.20)
    bars.append(bridge)
    if i == 0:
        export(bridge, ("X", 1.57079632679))

# Gauge board rests on a pair of narrow ledges. Maintain an exit between the stops.
locks = []
for sign in (-1, 1):
    for y in (21.65, 44.35):
        rib(tray, sign * 9.5, y, -10.45, 6.2, 1.6, 2.7)
    rib(tray, sign * 10.75, 33, -11.45, 2.2, 19.8, 0.90, 0.09)
    rib(tray, sign * 16.85, 33, -9.6, 1.9, 18.8, 4.8)
    for y in (24.55, 41.45):
        rib(tray, sign * 14.84, y, -9.65, 3.0, 2.1, 4.8)
    # Edge keys stand on the tray floor. Twin lips clear the connector bodies.
    key = solid(
        "P4D gauge key " + ("L" if sign < 0 else "R"), (sign * 14.38, 33, -7.0), (2.36, 14.0, 9.0)
    )
    for y in (27.45, 38.55):
        rib(key, sign * 13.27, y, -7.9, 4.48, 2.9, 2.4, 0.14)
    rib(key, sign * 14.38, 30.4, -1.72, 2.32, 3.4, 2.84)
    locks.append(key)
    # Turn over on the outer cheek to print without supports. Keep the two hands
    # separate as the upper stop is offset toward the hinge.
    export(key, ("Y", sign * 1.57079632679))
export(tray)
# Removable non-printed liner represents the nominal stack on the floor.
liner = solid("P4D liner", (0, -17, -11.25), (35.8, 59.8, 0.5), 0.12)
liner.data.materials[0] = O["Insulation"].data.materials[0]
for item in [*bars, *locks]:
    item["keeper"] = True

# Bring the P4C cable study into the assembly as distinct electrical parts.
with b.data.libraries.load(str(prev / "Harness.blend"), link=False) as (src, dst):
    dst.objects = [
        n
        for n in src.objects
        if n.startswith(
            (
                "Head",
                "Drive",
                "Cell",
                "Fuel gauge",
                "Power",
                "QT.",
                "FPC ",
                "Speaker pair",
                "J12 radar",
                "J13 ToF",
                "J1 OLED",
                "J5 TFT",
                "U5 Hall",
                "J11 enable",
                "J2 climate",
                "J3 light",
                "U4 I2S",
            )
        )
        or n == "QT"
    ]
for o in dst.objects:
    if o.name.startswith("FPC socket") or o.type not in {"CURVE", "MESH"}:
        O.remove(o, do_unlink=True)
        continue
    s.collection.objects.link(o)
    o.hide_render = False
    o.hide_viewport = False
    o["extra"] = True
    if o.type == "CURVE" or o.name.startswith("FPC "):
        o["wire"] = True
b.context.view_layer.update()
for o in s.objects:
    if "extra" in o:
        o.hide_set(False)
        if o.name.startswith(("Head", "Drive")) and o.matrix_world.translation.y < -63:
            o["flat_matrix"] = [x for row in o.matrix_world for x in row]
            pivot = Matrix.Translation((0, -59.96, 17.5))
            o.matrix_world = (
                pivot @ Matrix.Rotation(-0.27925268, 4, "X") @ pivot.inverted() @ o.matrix_world
            )
# Replace the two group centerlines by six individually serviceable lead paths.
# The free ends at the module are still reference positions, not a pinout.
for name in ("Fuel gauge", "Power"):
    ref = O[name]
    for i, x in enumerate(
        (19.05, 21.59, 24.13, 26.67) if name == "Fuel gauge" else (-25.4, -22.86)
    ):
        line = ref.copy()
        line.data = ref.data.copy()
        s.collection.objects.link(line)
        line.name = ("J6" if name == "Fuel gauge" else "J7") + " lead " + str(i + 1)
        line.data.bevel_depth = 0.32 if name == "Fuel gauge" else 0.46
        line.data.splines.clear()
        curve = line.data.splines.new("BEZIER")
        if name == "Fuel gauge":
            points = [
                (-3.3 + i * 2.2, 23, -9.2),
                (7.5 + i * 0.2, 15.85 + i * 1.22, -5.0 - 1.1 * i),
                (x - 1.3, 15.55 + i * 1.31, -4.3 - 1.12 * i),
                (x, 19.05, -3),
                (x, 19.05, -1.4),
            ]
        else:
            points = [
                (8.2 + 1.6 * i, 36, -6),
                (7 + i * 2, 46 + i * 2, -6),
                (-18, 46.7 + i * 1.65, -6),
                (x, 49.53, -3),
                (x, 49.53, -1.4),
            ]
        curve.bezier_points.add(len(points) - 1)
        for pt, v in zip(curve.bezier_points, points):
            pt.co = v
            pt.handle_left_type = pt.handle_right_type = "AUTO"
        line.hide_set(False)
    O.remove(ref, do_unlink=True)
b.context.view_layer.update()
print("WIRE COUNT", sum("wire" in o for o in s.objects), flush=True)
activate(tray)
b.ops.wm.save_as_mainfile(filepath=str(here / "P4D.blend"), compress=True)
