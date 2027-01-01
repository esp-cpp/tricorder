"""Run in Blender 5.3 with P4D.blend. Use -- preview or -- frames."""

import array
import math
import sys
from pathlib import Path

import bpy as b
from mathutils import Matrix as M
from mathutils import Vector as V

here = Path(__file__).resolve().parent
out = here / "frames"
out.mkdir(exist_ok=True)
sys.path.insert(0, str(here.parent / "P3"))
import route

T = M.Translation


def R(a):
    return M.Rotation(math.radians(a), 4, "X")


pivot = T((0, -59.96, 17.5))


def fold(a):
    return pivot @ R(-a) @ pivot.inverted()


s = b.context.scene
s.name = "P4D  /  Mechanical study"
s.frame_set(1)
b.context.preferences.filepaths.save_version = 0
O = b.data.objects


def material(name, c, m=0, r=0.34, e=0):
    mat = b.data.materials.new(name)
    mat.use_nodes = True
    sh = mat.node_tree.nodes.get("Principled BSDF")
    for k, v in [
        ("Base Color", (*c, 1)),
        ("Metallic", m),
        ("Roughness", r),
        ("Emission Color", (*c, 1)),
        ("Emission Strength", e),
    ]:
        sh.inputs[k].default_value = v
    mat.diffuse_color = (*c, 1)
    return mat


shell = material("Titanium", (0.24, 0.298, 0.38), 0.43, 0.29)
rear = material("Blue steel", (0.11, 0.149, 0.207), 0.52)
inlay = material("Ceramic", (0.018, 0.026, 0.049), 0.32, 0.23)
ink = material("Carbon", (0.006, 0.008, 0.013))
alloy = material("Bright nickel", (0.49, 0.58, 0.66), 0.8, 0.24)
gold = material("Pale gold", (0.88, 0.48, 0.139), 0.68)
key = material("Ivory", (0.94, 0.75, 0.51), 0.1)
resin = material("Insulating clips", (1, 0.247, 0.022), 0.18, 0.25)
board = material("Beryl solder mask", (0.017, 0.208, 0.171), 0.25)
accent = material("Indigo solder mask", (0.074, 0.087, 0.33), 0.31)
red = material("Alert", (0.95, 0.026, 0.012), 0, 0.2, 1)
amber = material("Amber", (1, 0.37, 0.028), 0, 0.2, 1.5)
blue = material("Ice", (0.14, 0.61, 1), 0, 0.2, 1.3)
aqua = material("Aqua", (0.02, 1, 0.68), 0, 0.23, 1.25)


def paint(o, m):
    if o.data.users > 1:
        o.data = o.data.copy()
    o.data.materials.clear()
    o.data.materials.append(m)


def place(o, g, A, m):
    o["unit"] = g
    o.matrix_world = A
    paint(o, m)
    return o


def bar(g, p, d, m, A=M.Identity(4), rad=0.12):
    b.ops.mesh.primitive_cube_add(size=1)
    o = b.context.object
    for v in o.data.vertices:
        v.co = V([u * z for u, z in zip(v.co, d)])
    o.name = g + " trim"
    mod = o.modifiers.new("Edge", "BEVEL")
    mod.width = rad
    mod.segments = 3
    return place(o, g, A @ T(p), m)


fontpath = Path("C:/Windows/Fonts/arialbd.ttf")
font = b.data.fonts.load(str(fontpath)) if fontpath.exists() else None


def label(g, p, title, size, m, A=M.Identity(4)):
    b.ops.object.text_add()
    o = b.context.object
    o.name = title
    t = o.data
    t.body = title
    if font:
        t.font = font
    t.align_x = t.align_y = "CENTER"
    t.size = size
    t.resolution_u = 5
    return place(o, g, A @ T(p), m)


def panel(name, w, h, dx, dy, A):
    a = array.array("H", (here / (name + ".bin")).read_bytes())
    img = b.data.images.new(name, w, h, float_buffer=True)
    rgba = []
    for j in reversed(range(h)):
        for v in a[j * w : j * w + w]:
            rgba.extend(
                (((v >> 11) / 31) ** 2.2, ((v >> 5 & 63) / 63) ** 2.2, ((v & 31) / 31) ** 2.2, 1)
            )
    img.pixels[:] = rgba
    img.pack()
    mat = material(name, (0, 0, 0), 0, 0.38, 1.25)
    nt = mat.node_tree
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Closest"
    nt.links.new(tex.outputs[0], nt.nodes.get("Principled BSDF").inputs["Emission Color"])
    b.ops.mesh.primitive_plane_add(size=1)
    o = b.context.object
    for v in o.data.vertices:
        v.co.x *= dx
        v.co.y *= dy
    place(o, "deck", A, mat)


for o in list(s.objects):
    if o.type not in ("MESH", "CURVE"):
        b.data.objects.remove(o, do_unlink=True)
        continue
    n = o.name
    if n.startswith("P4 35"):
        continue
    if "wire" in o:
        continue
    if n.startswith("Barrel"):
        print(n, o.matrix_world.translation, flush=True)
    d = "flat_matrix" in o
    if d:
        a = o["flat_matrix"]
        o.matrix_world = M([a[i : i + 4] for i in range(0, 16, 4)])
    x, y, z = o.matrix_world.translation
    g, m = ("switch", board) if d else ("pcb", board)
    if "keeper" in o:
        g, m = "clip", resin
    elif n == "P4D tray":
        g, m = "tray", rear
    elif n == "P4D liner":
        g, m = "tray", ink
    elif n in ("P4 pack gauge", "Insulation", "Gauge") or n.startswith("JST PH"):
        g, m = "cell", {"P4 pack gauge": alloy, "Gauge": accent, "Insulation": inlay}.get(n, key)
    elif n.startswith("Barrel"):
        g, m = "pin", alloy
    elif n.startswith(("Head", "Drive")):
        g = (
            "rear screws"
            if d
            else "screws"
            if z > 32 or (abs(x) > 33 and y < 10)
            else "nose"
            if y > 48
            else "pcb"
            if z < 4 or (abs(y - 16.5) < 0.5)
            else "deck"
        )
        m = ink if n.startswith("Drive") else alloy
        if not n.startswith("Drive"):
            print(n, tuple(round(i, 1) for i in (x, y, z)), flush=True)
    elif d:
        if n == "P4 back":
            g, m = "back", rear
        elif n.startswith(("Door disc", "Wake disc", "P4 door key", "Detent")) or n == "P4 door":
            g, m = (
                "face",
                shell
                if n == "P4 door"
                else (red if n.endswith("key.006") else key)
                if "key" in n
                else alloy,
            )
        elif n != "P4 door gauge":
            m = alloy if n.startswith("SW") else ink
    elif n.startswith(("P4 nose", "P4 radar", "P4 camera", "P4 depth", "P4 sensor comb")):
        g, m = (
            "nose",
            shell if n == "P4 nose" else rear if "comb" in n else inlay if "camera" in n else board,
        )
    elif n.startswith(
        (
            "P4 front",
            "P4 TFT",
            "P4 screen",
            "P4 OLED",
            "P4 BH",
            "P4 MAX",
            "P4 SHT",
            "P4 Speaker",
            "Catch disc",
            "P4 main key",
            "Hall",
            "Detent",
        )
    ):
        g, m = (
            "deck",
            shell
            if n == "P4 front"
            else key
            if "key" in n
            else inlay
            if "TFT" in n or "OLED" in n or "Speaker" in n
            else alloy
            if "disc" in n
            else rear
            if "bridge" in n
            else board,
        )
    elif n.startswith(("SW", "USB C", "J10 hold")):
        m = alloy
    elif n.startswith(("XIAO", "Sense", "IMU PCB")):
        m = accent
    elif n != "P4 main gauge":
        m = key if "socket" in n or "plug" in n else ink
    place(o, g, o.matrix_world.copy(), m)
panel("tft", 240, 240, 29, 29, T((9, -10, 15.34)))
panel("oled", 128, 64, 24, 12, T((0, 28.45, 21.05)) @ R(45) @ T((0, 0, 2.06)))
A = T((0, -99.21, 1)) @ R(180)
bar("back", (0, 0, 0.04), (62, 52, 0.42), inlay, A, 0.2)
for j in range(9):
    bar("back", (0, 20 - j * 2.68, 0.28), (54, 1.33, 0.25), rear, A)
bar("back", (0, -6, 0.29), (54, 1.85, 0.25), gold, A)
label("back", (-15, -14, 0.3), "TR-580", 6, key, A)
label("back", (13, -14, 0.3), "SCIENCE   /   P4D", 2.83, alloy, A)
for j, m in enumerate([red, amber, blue]):
    bar("back", (25 - j * 5, -20, 0.29), (3.8, 0.9, 0.2), m, A)
for x, y, n in [
    (-23, -79.86, "ACPT"),
    (-23, -88.46, "POOL"),
    (-7.5, -79.86, "INTRSHP"),
    (-7.5, -88.46, "TRICRDR"),
    (22, -82.46, "EMRG"),
    (-23, -110.46, "FWD"),
    (-23, -121.46, "INPUT"),
    (-7.5, -110.46, "RVS"),
    (-7.5, -121.46, "ERASE"),
    (7.5, -115.46, "I"),
    (23, -115.46, "E"),
]:
    label("face", (x, y, 18.23), n, 2.35 if len(n) > 5 else 3, ink)
for i, x in enumerate([-20.32, 0, 20.32]):
    label("deck", (x, -35.56, 16.32), ["MODE", "HOLD", "RF"][i], 3.35, ink)
    bar("deck", (x, -46.5, 14.72), (7.6, 3.2, 0.63), [red, amber, blue][i])
for j in range(4):
    bar("deck", (-21, 4 - j * 8, 14.72), (10.3, 3.2, 0.63), [aqua, blue, amber, red][j])
for i, (x, y) in enumerate([(-21.4, 35.25), (-16, 37), (-6.1, 42), (-6.1, 46.6)]):
    bar("deck", (x, y, 34.95), (3, 2, 0.55), [amber, red, blue, aqua][i])
bar("face", (0, -99, 17.73), (55, 6.15, 0.18), inlay)
for i, m in enumerate([gold, amber, red, red, amber, blue, aqua, blue, amber, gold]):
    bar("face", (-23.4 + 5.2 * i, -99, 17.86), (4.55, 2.3, 0.19), m)
for x, y in ((8.89, -86.51), (0, -124.61)):
    bar("face", (x, y, 17.68), (2.6, 2.6, 0.44), aqua)
for g, x, y, w, h, z in [
    ("pcb", -1, 10, 6, 5, 7.6),
    ("pcb", 0, 41, 8, 6, 9.61),
    ("cell", 0, 33, 4, 4, -9.4),
]:
    bar(g, (x, y, z + 0.45), (w, h, 0.9), ink)
    for j in range(6):
        for sign in [-1, 1]:
            bar(
                g,
                (x + (j - 2.5) * w / 6, y + sign * (h / 2 + 0.36), z + 0.13),
                (0.41, 1, 0.28),
                gold,
            )
label("pcb", (11, -17, 1.62), "P4D   /   MAIN", 3, key)
# Use KiCad pad locations for the finish study. Keep cosmetic details out of the fit meshes.
import csv
import re

pcb = (here.parent / "P3/Main/Tricorder.kicad_pcb").read_text()
for rec in pcb.split('(footprint "')[1:]:
    match = re.search(r"\(at ([-.0-9]+) ([-.0-9]+)([^)]*)\)", rec)
    for x, y in re.findall(r'\(pad "[^"]+" thru_hole \S+\s+\(at ([-.0-9]+) ([-.0-9]+)', rec):
        x = float(x) + float(match[1]) - 130.48
        y = 127.15 - float(match[2]) - float(y)
        b.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.91, depth=0.10)
        place(b.context.object, "pcb", T((x, y, 1.61)), gold)
        b.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.48, depth=0.12)
        place(b.context.object, "pcb", T((x, y, 1.62)), ink)
for row in csv.DictReader((here.parent / "P3/Main.csv").open()):
    x, y = float(row["x"]), float(row["y"])
    n = row["ref"]
    if n[0] in "RC":
        bar("pcb", (x, y, 1.9), (1.55, 0.76, 0.52), alloy)
        bar("pcb", (x, y, 1.95), (1, 0.8, 0.54), ink if n[0] == "R" else gold)
    if n in ["U2", "U3", "U6"]:
        bar("pcb", (x, y, 2.26), (8.3, 6.9, 1.32), ink)
        label("pcb", (x, y, 2.95), n, 1.8, alloy)
        for i in range(8):
            for dy in [-3.84, 3.84]:
                bar("pcb", (x + i - 3.5, y + dy, 1.83), (0.47, 1.18, 0.45), alloy)

flex = O["P4 35 mm live flex"]
paint(flex, gold)
flex.shape_key_add(name="Open")
ks = flex.data.shape_keys
ks.use_relative = False
for a in range(17, 181):
    k = flex.shape_key_add(name=str(a), from_mix=False)
    k.interpolation = "KEY_LINEAR"
    for j, p in enumerate(route.run(a)):
        for i, x in enumerate([-2.55, 2.55]):
            k.data[2 * j + i].co = (x, p.real, p.imag)
parts = [(o, o["unit"], o.matrix_world.copy()) for o in s.objects if "unit" in o]
wires = [o for o in s.objects if "wire" in o]
for o in [flex, *wires]:
    for f in [1, 81, 82, 220, 221, 301]:
        o.hide_render = o.hide_viewport = 82 <= f <= 220
        for prop in ["hide_render", "hide_viewport"]:
            o.keyframe_insert(prop, frame=f)
    if o.type == "CURVE":
        for f, v in [(1, 1), (71, 1), (82, 0.001), (220, 0.001), (231, 1), (301, 1)]:
            o.data.bevel_factor_end = v
            o.data.keyframe_insert("bevel_factor_end", frame=f)


def light(p, c, power, size):
    b.ops.object.light_add(type="AREA", location=p)
    o = b.context.object
    o.rotation_euler = (-V(p)).to_track_quat("-Z", "Y").to_euler()
    o.data.energy = power
    o.data.shape = "DISK"
    o.data.size = size
    o.data.color = c


light((-130, -115, 240), (1, 0.88, 0.76), 500000, 210)
light((100, 130, 125), (0.68, 0.85, 1), 455000, 110)
light((175, -90, -25), (0.68, 0.78, 1), 210000, 180)
light((-98, 35, -120), (0.92, 0.65, 0.45), 120000, 90)
s.world = b.data.worlds.new("Midnight")
s.world.use_nodes = True
bg = s.world.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.009, 0.016, 0.032, 1)
b.ops.object.camera_add()
cam = s.camera = b.context.object
cam.data.type = "ORTHO"
cam.data.clip_end = 1500
s.render.resolution_x = 1600
s.render.resolution_y = 1200
s.render.resolution_percentage = 100
s.render.fps = 24
s.frame_start = 1
s.frame_end = 300


def ease(f, p, q):
    u = max(0, min(1, (f - p) / (q - p)))
    return u * u * (3 - 2 * u)


for f in range(1, 302, 2):
    t = min(f, 302 - f)
    u = ease(t, 6, 63)
    a = 180 - 164 * u
    turn = fold(a)
    ks.eval_time = 10 * (a - 16)
    ks.keyframe_insert("eval_time", frame=f)
    pin = ease(t, 72, 89)
    split = ease(t, 88, 106)
    nose = ease(t, 88, 100)
    lift = ease(t, 99, 127)
    drop = ease(t, 105, 136)
    clip = ease(t, 119, 142)
    shift = {
        "pcb": 0,
        "deck": 52 * lift,
        "nose": 52 * lift,
        "tray": -64 * drop,
        "cell": -38 * drop,
        "clip": -38 * drop + 19 * clip,
        "switch": -15 * lift,
        "face": 17 * lift,
        "back": -49 * lift,
        "rear screws": -49 * lift - 15 * pin,
        "screws": 52 * lift + 18 * pin,
        "pin": 0,
    }
    for o, g, A in parts:
        z = shift[g]
        if g in ("switch", "face", "back", "rear screws"):
            pose = T((0, -32 * split, 0)) @ turn @ T((0, 0, z)) @ A
        else:
            pose = (
                T(
                    (
                        (1 if A.translation.x > 0 else -1) * 42 * pin if g == "pin" else 0,
                        31 * nose if g == "nose" else 0,
                        z,
                    )
                )
                @ A
            )
        o.matrix_world = pose
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_euler", frame=f)
    v = ease(t, 64, 151)
    r = ease(t, 5, 30)
    cam.location = (
        V(
            (0.55 + 0.55 * u + 0.45 * v, -0.75 + 0.24 * u + 0.24 * v, 1.97 - 0.2 * u - 1.09 * v)
        ).normalized()
        * 510
    )
    cam.rotation_euler = (-cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.location += V((0, -45 * ease(t, 23, 54), 10 - 6 * math.sin(u * math.pi) - 21 * v))
    cam.data.ortho_scale = 209 + 58 * r + 121 * ease(t, 69, 129)
    cam.data.keyframe_insert("ortho_scale", frame=f)
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
s.render.engine = "CYCLES"
s.cycles.device = "CPU"
s.cycles.denoiser = "OPENIMAGEDENOISE"
prefs = b.context.preferences.addons["cycles"].preferences
try:
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    if any(dev.type == "OPTIX" for dev in prefs.devices):
        for dev in prefs.devices:
            dev.use = dev.type == "OPTIX"
        s.cycles.device = "GPU"
        s.cycles.denoiser = "OPTIX"
except (TypeError, RuntimeError):
    print("OptiX unavailable, rendering with the CPU.")
s.cycles.samples = 32
s.cycles.use_denoising = True
s.cycles.max_bounces = 3
s.render.use_persistent_data = True
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
s.render.image_settings.compression = 12
s.render.film_transparent = False
s.render.filepath = "//frames/"
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
s.frame_set(1)
for a in b.context.screen.areas:
    if a.type == "VIEW_3D":
        a.spaces.active.region_3d.view_perspective = "CAMERA"
        a.spaces.active.overlay.show_overlays = False
if "preview" in sys.argv:
    s.render.resolution_percentage = 34
    s.cycles.samples = 4
    for f in [1, 24, 32, 40, 48, 65, 90, 114, 151]:
        s.frame_set(f)
        s.render.filepath = str(out / f"p{f}.png")
        b.ops.render.render(write_still=True)
else:
    b.ops.wm.save_as_mainfile(filepath=str(here / "P4D loop.blend"), compress=True)
    if "frames" in sys.argv:
        s.frame_end = 151
        b.ops.render.render(animation=True)
        sys.path.insert(0, str(here))
        from retention import render_detail

        render_detail()
