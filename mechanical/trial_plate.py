"""Pack the sensor, electronics and hinge trials into separate 3MF files."""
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


def add(name, x, y, front_up=False, flat=False, invert=False):
    folder = "print" if name.endswith("keeper") or name in ("Door key","IMU bridge") else "fit"
    if name.endswith(" mock"):
        folder = "draft"
    data = (root / folder / (name + ".stl")).read_bytes()
    points, triangles = {}, []
    sign = 1 if front_up else -1
    for row in struct.iter_unpack("<12fH", data[84:]):
        triangle = []
        for start in (3, 6, 9):
            a, b, c = row[start:start+3]
            # Rotate about X, preserving triangle winding.
            point = (a,b,c) if flat else (a, -sign*c, sign*b)
            if invert:
                point = (a,-b,-c)
            triangle.append(points.setdefault(point, len(points)))
        triangles.append(triangle)
    lo = list(map(min, zip(*points)))
    hi = list(map(max, zip(*points)))
    w, h = hi[0]-lo[0], hi[1]-lo[1]
    for left, bottom, right, top in footprints:
        assert x+w+3 <= left or x >= right+3 or y+h+3 <= bottom or y >= top+3, name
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


def save(path):
    with ZipFile(path, "w", ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", """<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
        <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
        <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
        </Types>""")
        archive.writestr("_rels/.rels", """<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
        <Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
        </Relationships>""")
        archive.writestr("3D/3dmodel.model", ET.tostring(model, encoding="utf-8", xml_declaration=True))

add("Crown Fascia", 4, 4)
add("Radar keeper", 4, 31)
add("Camera keeper", 48, 31)
add("ToF keeper", 73, 31)
add("Radar blank", 4, 53)
add("Camera blank", 48, 53, True)
add("ToF blank", 68, 53, True)
add("Insert trial", 4, 67)
save(root/"fit"/"Sensor trial.3mf")

resources.clear()
build.clear()
footprints.clear()
for name,x,y in [
    ("Main",4,4), ("Door",70,4), ("Cell",70,72), ("Gauge",110,112),
    ("TFT",110,73), ("OLED",4,125), ("Light",36,125), ("Motion",69,136),
    ("Speaker",140,112), ("Switch",148,112), ("Amplifier",110,138), ("Humidity",134,138)
]:
    add(name+" mock",x,y,flat=True)
add("IMU bridge",4,148,flat=True,invert=True)
save(root/"draft"/"Interior trial.3mf")

resources.clear()
build.clear()
footprints.clear()
add("IMU carrier mock",4,4,flat=True)
add("Motion mock",52,4,flat=True)
add("IMU bridge",52,26,flat=True,invert=True)
save(root/"draft"/"IMU trial.3mf")

resources.clear()
build.clear()
footprints.clear()
for name,x,y in [
    ("Right Housing",4,4), ("Right Fascia",43,4), ("Right Door back",4,38),
    ("Right Flip shield",43,38), ("Hall Fascia",82,4), ("Hall Flip shield",82,23),
    ("Door key",82,38)
]:
    add(name,x,y,flat=True,invert=name.startswith("Hall") or name=="Door key")
save(root/"fit"/"Hinge trial.3mf")
