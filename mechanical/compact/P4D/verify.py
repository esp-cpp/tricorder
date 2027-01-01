"""Check saved P4D projects and the results of the local PrusaSlicer export."""

import argparse
import csv
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

EXPECTED = {"00d P4D retention trial": 7, "01 P4D body": 13}


def verify_project(file, selected):
    with ZipFile(file) as z:
        damaged = z.testzip()
        if damaged:
            raise ValueError(f"{file}: corrupt member {damaged}")
        cfg = z.read("Metadata/Slic3r_PE.config").decode()
        if "support_material_style = organic" not in cfg or "PolyLite PC" not in cfg:
            raise ValueError(f"{file}: wrong support style or filament")
        models = ET.fromstring(z.read("Metadata/Slic3r_PE_model.config"))
        objects = models.findall("object")
        if len(objects) != len(selected):
            raise ValueError(f"{file}: object count differs from parts.csv")
        for obj, row in zip(objects, selected):
            flags = {n.get("key"): n.get("value") for n in obj.findall("metadata")}
            if (
                flags.get("name") != row["part"]
                or flags.get("support_material", "0") != row["supports"]
            ):
                raise ValueError(f"{file}: unexpected part or support setting for {row['part']}")
    print(file.name, len(selected), "parts")


def verify_slice(file, work, needs_support):
    log = (work / (file.stem + ".log")).read_text(errors="replace").lower()
    if any(t in log for t in ("conflict", "[error]", "warning", "failed")):
        raise ValueError(f"{file}: inspect the slicer log")
    path = work / (file.stem + ".gcode")
    if not path.stat().st_size or path.stat().st_mtime < file.stat().st_mtime:
        raise ValueError(f"{path}: empty or stale slice")
    with path.open(errors="replace") as gcode:
        kinds = Counter(line.strip() for line in gcode if line.startswith(";TYPE:"))
    if not kinds or any(k.startswith(";TYPE:Support") for k in kinds) != needs_support:
        raise ValueError(f"{path}: missing toolpaths or unexpected supports")


def verify(beds, work):
    with (beds / "parts.csv").open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    manifest = Counter(row["bed"] for row in rows)
    if manifest != EXPECTED:
        raise ValueError(f"Unexpected bed names or part counts in parts.csv: {manifest}")
    projects = {p.stem: p for p in beds.glob("*.3mf") if p.is_file()}
    missing = manifest.keys() - projects.keys()
    extra = projects.keys() - manifest.keys()
    if missing or extra:
        raise ValueError(f"3MF mismatch. Missing: {sorted(missing)}. Unexpected: {sorted(extra)}")
    for name, file in sorted(projects.items()):
        selected = [r for r in rows if r["bed"] == name]
        verify_project(file, selected)
        if work is not None:
            verify_slice(file, work, any(r["supports"] == "1" for r in selected))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--projects-only",
        action="store_true",
        help="Validate saved projects without local slicer output",
    )
    here = Path(__file__).resolve().parent
    work = None if parser.parse_args().projects_only else here.parents[2] / "build/p4d/beds"
    verify(here / "PolyLite PC", work)
