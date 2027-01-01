"""Build a self-contained static console from the same sources as the QEMU guest."""
from pathlib import Path
import shutil
import sys
import subprocess

from idf_component_tools.hash_tools.validate import validate_hash_eq_hashdir
from idf_component_tools.lock import LockManager
from idf_component_tools.sources.fetcher import ComponentFetcher

root = Path(__file__).resolve().parents[2]
sim = root / "sim"
out = sim / "build/pages"
out.mkdir(parents=True, exist_ok=True)
emcc = shutil.which("em++")
if not emcc:
    raise SystemExit("Activate emsdk before running this script")


def graphics_components():
    """Restore only the host sources from the guest lock, without installing ESP-IDF."""
    guest = LockManager(sim / "dependencies.lock").load().solved_components
    device = LockManager(root / "dependencies.lock").load().solved_components
    components = {}
    for name in ("lcars", "render2d", "dirty_regions", "render3d",
                 "math", "collision", "format"):
        key = f"espp/{name}"
        package = guest[key]
        if not package.component_hash or package.component_hash != device[key].component_hash:
            raise SystemExit(f"{key} differs between builds. Refresh both ESP-IDF lockfiles.")
        # Reuse a matching QEMU installation read-only. A browser-only build
        # downloads into its own ignored folder, never into the guest project.
        directory = sim / "managed_components" / f"espp__{name}"
        if not matches(directory, package.component_hash):
            directory = sim / "build/web-components" / f"espp__{name}"
            if not matches(directory, package.component_hash):
                print(f"Fetching {package}", flush=True)
                ComponentFetcher(package, directory).download()
        validate_hash_eq_hashdir(directory, package.component_hash)
        components[name] = directory
    return components


def matches(directory, expected):
    marker = directory / ".component_hash"
    return marker.is_file() and marker.read_text(encoding="ascii").strip() == expected


components = graphics_components()
includes = [f"-I{path / 'include'}" for path in components.values()]
includes.append(f"-I{components['format'] / 'detail/fmt/include'}")
graphics = [components["render2d"] / "src/render2d.cpp",
            components["dirty_regions"] / "src/dirty_regions.cpp"]
if "--test" in sys.argv:
    benchmark = sim / "build/graphics-test.js"
    subprocess.run([emcc, "-std=c++20", "-O2", *includes, root / "tests/graphics.cpp",
                    *graphics, "-o", benchmark], check=True)
    subprocess.run(["node", benchmark], check=True)

subprocess.run([
    emcc, "-std=c++20", "-O3", "--no-entry", "-sMODULARIZE", "-sEXPORT_ES6",
    "-sENVIRONMENT=web,node", "-sFILESYSTEM=0", "-sEXPORTED_RUNTIME_METHODS=UTF8ToString,HEAPU16",
    *includes,
    sim / "web/browser.cpp", components["render3d"] / "src/render3d.cpp",
    *graphics,
    "-o", out / "tricorder.mjs",
], check=True)
html = (sim / "console.html").read_text(encoding="utf8")
html = html.replace('<html lang="en">', '<html lang="en" data-wasm>').replace('QEMU', 'WebAssembly')
gallery = (sim / "web/boards.html").read_text(encoding="utf8")
assert html.count("</details>") == 1
license_file = "Antonio-OFL.txt"
shutil.copyfile(root / "fonts/antonio/OFL.txt", out / license_file)
credit = f'<p><a href="{license_file}">Antonio font · SIL Open Font License 1.1</a></p>'
html = html.replace("</details>", credit + "</details>\n" + gallery)
shutil.copytree(sim / "web/boards", out / "boards", dirs_exist_ok=True)
(out / "index.html").write_text(html, encoding="utf8")
shutil.copyfile(sim / "web/adapter.mjs", out / "adapter.mjs")
for cue in ("boot", "scan", "save", "tick", "transport"):
    shutil.copyfile(root / f"main/{cue}.wav", out / f"{cue}.wav")
