"""Build a self-contained static console from the same sources as the QEMU guest."""
from pathlib import Path
import shutil
import sys
import subprocess

root = Path(__file__).resolve().parents[2]
sim = root / "sim"
components = root / "vendor/espp/components"
out = sim / "build/pages"
out.mkdir(parents=True, exist_ok=True)
emcc = shutil.which("em++")
if not emcc:
    raise SystemExit("Activate emsdk before running this script")
modules = ("render2d", "widgets", "instruments", "dirty_regions", "render3d",
           "math", "collision", "format", "format/detail/fmt")
includes = [f"-I{components / name / 'include'}" for name in modules]
graphics = [components / "render2d/src/render2d.cpp", components / "dirty_regions/src/dirty_regions.cpp"]
if "--test" in sys.argv:
    benchmark = sim / "build/graphics-test.js"
    subprocess.run([emcc, "-std=c++20", "-O2", *includes, root / "tests/graphics.cpp",
                    *graphics, "-o", benchmark], check=True)
    subprocess.run(["node", benchmark], check=True)

subprocess.run([
    emcc, "-std=c++20", "-O3", "--no-entry", "-sMODULARIZE", "-sEXPORT_ES6",
    "-sENVIRONMENT=web,node", "-sFILESYSTEM=0", "-sEXPORTED_RUNTIME_METHODS=UTF8ToString,HEAPU16",
    *includes,
    sim / "web/browser.cpp", components / "render3d/src/render3d.cpp",
    *graphics,
    "-o", out / "tricorder.mjs",
], check=True)
html = (sim / "console.html").read_text(encoding="utf8")
html = html.replace('<html lang="en">', '<html lang="en" data-wasm>').replace('QEMU', 'WebAssembly')
gallery = (sim / "web/boards.html").read_text(encoding="utf8")
assert html.count("</details>") == 1
html = html.replace("</details>", "</details>\n" + gallery)
shutil.copytree(sim / "web/boards", out / "boards", dirs_exist_ok=True)
(out / "index.html").write_text(html, encoding="utf8")
shutil.copyfile(sim / "web/adapter.mjs", out / "adapter.mjs")
for cue in ("boot", "scan", "save", "tick", "transport"):
    shutil.copyfile(root / f"main/{cue}.wav", out / f"{cue}.wav")
