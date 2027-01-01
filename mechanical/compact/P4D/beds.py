"""Build P4D projects with the P4C body profile. Supply the path to PrusaSlicer's console."""

import csv
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

here = Path(__file__).resolve().parent
root = here.parents[1]
prev = here.parent / "P4C"
template_path = prev / "PolyLite PC/01 P4C body.3mf"
slicer = sys.argv[1]
out = here / "PolyLite PC"
work = root.parent / "build/p4d/beds"
for folder in (work, out):
    folder.mkdir(exist_ok=True, parents=True)
with ZipFile(template_path) as original:
    lines = original.read("Metadata/Slic3r_PE.config").decode().splitlines()
cfg = dict(line[2:].split(" = ", 1) for line in lines if line.startswith("; ") and " = " in line)
assert cfg["support_material_style"] == "organic" and cfg["support_material_buildplate_only"] == "1"
assert not any(cfg.get(k) for k in ("post_process", "print_host", "printhost_apikey"))
manifest = []
objects = []


# Transform each part onto its intended bearing surface, without scaling.
def pose(pt, face):
    x, y, z = pt
    return {
        "base": (x, y, z),
        "top": (x, -y, -z),
        "front": (x, z, -y),
        "rear": (x, -z, y),
        "side": (y, z, x),
        "turn": (-y, x, z),
        "toe": (x, (-y - z) / 2**0.5, (y - z) / 2**0.5),
    }[face]


def part(name, x, y, face="base", support=False, count=1, dx=0, dy=0):
    f = (here if name.startswith("P4D") else prev) / "print" / (name + ".stl")
    vertices = {}
    faces = []
    for row in struct.iter_unpack("<12fH", f.read_bytes()[84:]):
        faces.append(tuple(vertices.setdefault(row[i : i + 3], len(vertices)) for i in (3, 6, 9)))
    points = list(vertices)
    source = f.relative_to(root).as_posix()
    points = [pose(p, face) for p in points]
    low = [min(d) for d in zip(*points)]
    points = [tuple(round(c - l, 6) for c, l in zip(p, low)) for p in points]
    w, h, z = map(max, zip(*points))
    for i in range(count):
        a, b = x + i * dx, y + i * dy
        assert min(a, b) >= 7 and a + w <= 243 and b + h <= 203, name
        for other, u, v, ow, oh, *_ in objects:
            assert a + w + 4 <= u or u + ow + 4 <= a or b + h + 4 <= v or v + oh + 4 <= b, (
                name,
                other,
            )
        title = name + (f" {i + 1:02}" if count > 1 else "")
        objects.append((title, a, b, w, h, z, points, faces, support, source))


def bed(title, brim):
    model = ET.Element(
        "model",
        unit="millimeter",
        xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02",
    )
    resources = ET.SubElement(model, "resources")
    build = ET.SubElement(model, "build")
    for i, (name, x, y, w, h, z, vs, ts, support, source) in enumerate(objects, 1):
        manifest.append(
            (title, i, name, source, x, y, round(w, 2), round(h, 2), round(z, 2), int(support))
        )
        obj = ET.SubElement(resources, "object", id=str(i), name=name, type="model")
        mesh = ET.SubElement(obj, "mesh")
        verts = ET.SubElement(mesh, "vertices")
        for a, b, c in vs:
            ET.SubElement(verts, "vertex", x=str(a), y=str(b), z=str(c))
        tris = ET.SubElement(mesh, "triangles")
        for a, b, c in ts:
            ET.SubElement(tris, "triangle", v1=str(a), v2=str(b), v3=str(c))
        ET.SubElement(build, "item", objectid=str(i), transform=f"1 0 0 0 1 0 0 0 1 {x} {y} 0")
    source = work / (title + ".3mf")
    native = work / (title + "-native.3mf")
    with ZipFile(template_path) as template, ZipFile(source, "w", ZIP_DEFLATED) as z:
        for f in ("[Content_Types].xml", "_rels/.rels"):
            z.writestr(f, template.read(f))
        z.writestr("3D/3dmodel.model", ET.tostring(model, encoding="utf-8", xml_declaration=True))
    subprocess.run([slicer, "--dont-arrange", "--export-3mf", "-o", native, source], check=True)
    # The CLI exports model geometry only. Supply the saved print settings,
    # and restrict supports to the objects that actually need them.
    project = out / (title + ".3mf")
    with ZipFile(native) as src, ZipFile(project, "w", ZIP_DEFLATED) as z:
        for f in src.namelist():
            data = src.read(f)
            if f == "Metadata/Slic3r_PE_model.config":
                tree = ET.fromstring(data)
                assert len(tree.findall("object")) == len(objects)
                for o in tree.findall("object"):
                    entry = objects[int(o.get("id")) - 1]
                    # PrusaSlicer assigns the project basename to a lone object.
                    if len(objects) == 1:
                        for tag in o.iter("metadata"):
                            if tag.get("key") == "name" and tag.get("value") == title:
                                tag.set("value", entry[0])
                    assert o.find("metadata").get("value") == entry[0]
                    if entry[8]:
                        o.insert(
                            1,
                            ET.Element(
                                "metadata", type="object", key="support_material", value="1"
                            ),
                        )
                data = ET.tostring(tree, encoding="utf-8", xml_declaration=True)
            z.writestr(f, data)
        settings = dict(cfg, brim_width=str(brim))
        z.writestr(
            "Metadata/Slic3r_PE.config", "".join(f"; {k} = {v}\n" for k, v in settings.items())
        )
    objects.clear()
    with (work / (title + ".log")).open("w") as log:
        subprocess.run(
            [slicer, "--dont-arrange", "--export-gcode", "-o", work / (title + ".gcode"), project],
            stdout=log,
            stderr=subprocess.STDOUT,
            check=True,
        )


part("P4D trial saddle", 63, 117)
part("P4D pack section", 68, 95)
part("P4D battery bridge", 64, 78)
part("P4D trial gauge", 127, 111)
part("P4D gauge dummy", 133, 82)
part("P4D gauge key L", 175, 91)
part("P4D gauge key R", 175, 114)
bed("00d P4D retention trial", 2)
part("P4D tray", 27, 42, support=True)
part("P4 front", 145, 42, "top", True)
part("P4 nose", 145, 166, "front")
part("P4 OLED bridge", 24, 183)
part("P4 BH1750 bridge", 89, 183)
part("P4 MAX98357A bridge", 42, 16, "turn")
part("P4 SHT31 bridge", 81, 14)
part("P4 Speaker bridge", 163, 12, "turn")
part("P4D battery bridge", 119, 48, "turn", count=2, dy=61)
part("P4D gauge key L", 120, 168)
part("P4D gauge key R", 120, 188)
part("P4D gauge dummy", 115, 9)
bed("01 P4D body", 7)
with (out / "parts.csv").open("w", newline="") as stream:
    csv.writer(stream).writerows(
        [
            ("bed", "number", "part", "source", "x", "y", "width", "depth", "height", "supports"),
            *manifest,
        ]
    )
