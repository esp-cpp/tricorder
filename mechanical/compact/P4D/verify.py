"""Check saved P4D projects and the results of the local PrusaSlicer export."""

import csv
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

here = Path(__file__).resolve().parent
beds = here / "PolyLite PC"
work = here.parents[2] / "build/p4d/beds"
with (beds / "parts.csv").open() as f:
    rows = list(csv.DictReader(f))
for file in sorted(beds.glob("*.3mf")):
    selected = [r for r in rows if r["bed"] == file.stem]
    with ZipFile(file) as z:
        assert z.testzip() is None
        cfg = z.read("Metadata/Slic3r_PE.config").decode()
        assert "support_material_style = organic" in cfg and "PolyLite PC" in cfg
        models = ET.fromstring(z.read("Metadata/Slic3r_PE_model.config"))
        objects = models.findall("object")
        assert len(objects) == len(selected) == (7 if file.name.startswith("00") else 13)
        for o, r in zip(objects, selected):
            flags = {n.get("key"): n.get("value") for n in o.findall("metadata")}
            assert (
                flags["name"] == r["part"] and flags.get("support_material", "0") == r["supports"]
            )
    log = (work / (file.stem + ".log")).read_text(errors="replace").lower()
    assert not any(t in log for t in ("conflict", "[error]", "warning", "failed"))
    path = work / (file.stem + ".gcode")
    assert path.stat().st_mtime >= file.stat().st_mtime
    kinds = Counter(l.strip() for l in path.open(errors="replace") if l.startswith(";TYPE:Support"))
    assert bool(kinds) == file.name.startswith("01")
    print(file.name, len(objects), "parts", dict(kinds))
