"""Run the kit validators against incomplete copies, never the working print files."""

import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from check import EXPECTED as MESHES
from check import check_exports, check_mesh
from verify import EXPECTED as PROJECTS
from verify import verify

HERE = Path(__file__).resolve().parent


class PrintKitTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.beds = self.root / "beds"
        shutil.copytree(HERE / "PolyLite PC", self.beds)

    def test_missing_meshes(self):
        folder = self.root / "print"
        with self.assertRaises(FileNotFoundError):
            check_exports(folder)
        folder.mkdir()
        with self.assertRaises(FileNotFoundError):
            check_exports(folder)
        for missing in MESHES:
            with self.subTest(missing=missing):
                for name in MESHES - {missing}:
                    shutil.copyfile(HERE / "print" / name, folder / name)
                (folder / missing).unlink(missing_ok=True)
                with self.assertRaisesRegex(FileNotFoundError, missing):
                    check_exports(folder)

    def test_bad_stl_size(self):
        target = self.root / "broken.stl"
        for content in [b"", bytes(84), (HERE / "print/P4D tray.stl").read_bytes()[:-1]]:
            target.write_bytes(content)
            with self.assertRaises(ValueError):
                check_mesh(target)

    def test_missing_projects(self):
        for name in PROJECTS:
            with self.subTest(name=name):
                path = self.beds / (name + ".3mf")
                path.unlink()
                with self.assertRaisesRegex(ValueError, name):
                    verify(self.beds, None)
                shutil.copyfile(HERE / "PolyLite PC" / path.name, path)
        for path in self.beds.glob("*.3mf"):
            path.unlink()
        with self.assertRaisesRegex(ValueError, "Missing"):
            verify(self.beds, None)

    def test_unlisted_project(self):
        (self.beds / "unexpected.3mf").touch()
        with self.assertRaisesRegex(ValueError, "unexpected"):
            verify(self.beds, None)

    def test_empty_manifest(self):
        (self.beds / "parts.csv").write_text("bed,part,supports\n")
        with self.assertRaisesRegex(ValueError, "parts.csv"):
            verify(self.beds, None)
