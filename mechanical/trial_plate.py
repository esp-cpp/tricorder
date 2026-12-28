"""Pack the Rev K sensor trial into a portable, multi-object 3MF."""
from pathlib import Path
import struct
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parent
model = ET.Element("model", unit="millimeter",
                   xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02")
resources = ET.SubElement(model, "resources")
build = ET.SubElement(model, "build")
footprints = []


def add(name, x, y, front_up=False):
    folder = "print" if name.endswith("keeper") else "fit"
    data = (root / folder / (name + ".stl")).read_bytes()
    points, triangles = {}, []
    sign = 1 if front_up else -1
    for row in struct.iter_unpack("<12fH", data[84:]):
        triangle = []
        for start in (3, 6, 9):
            a, b, c = row[start:start+3]
            # Rotate about X, preserving triangle winding.
            point = (a, -sign*c, sign*b)
            triangle.append(points.setdefault(point, len(points)))
        triangles.append(triangle)
    lo = list(map(min, zip(*points)))
    hi = list(map(max, zip(*points)))
    w, h = hi[0]-lo[0], hi[1]-lo[1]
    for left, bottom, right, top in footprints:
        assert x+w+3 <= left or x >= right+3 or y+h+3 <= bottom or y >= top+3
    footprints.append((x, y, x+w, y+h))
    ident = str(len(footprints))
    obj = ET.SubElement(resources, "object", id=ident, name=name, type="model")
    mesh = ET.SubElement(obj, "mesh")
    verts = ET.SubElement(mesh, "vertices")
    for a, b, c in points:
        ET.SubElement(verts, "vertex", x=f"{a-lo[0]:.8f}", y=f"{b-lo[1]:.8f}", z=f"{c-lo[2]:.8f}")
    faces = ET.SubElement(mesh, "triangles")
    for i, j, k in triangles:
        ET.SubElement(faces, "triangle", v1=str(i), v2=str(j), v3=str(k))
    ET.SubElement(build, "item", objectid=ident, transform=f"1 0 0 0 1 0 0 0 1 {x} {y} 0")


add("Crown Fascia", 4, 4)
add("Radar keeper", 4, 31)
add("Camera keeper", 48, 31)
add("ToF keeper", 73, 31)
add("Radar blank", 4, 53)
add("Camera blank", 48, 53, True)
add("ToF blank", 68, 53, True)
add("Insert trial", 4, 67)
with ZipFile(root / "fit" / "Sensor trial.3mf", "w", ZIP_DEFLATED) as archive:
    archive.writestr("[Content_Types].xml", """<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
    <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
    <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
    </Types>""")
    archive.writestr("_rels/.rels", """<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
    <Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
    </Relationships>""")
    archive.writestr("3D/3dmodel.model", ET.tostring(model, encoding="utf-8", xml_declaration=True))
