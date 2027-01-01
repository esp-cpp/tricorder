"""Render just the lower tray and six leads from the saved animation."""

from pathlib import Path

import bpy as b
from mathutils import Vector as V


def render_detail():
    here = Path(__file__).resolve().parent
    s = b.context.scene
    cam = s.camera
    s.frame_set(65)
    s.cycles.samples = 16
    for o in s.objects:
        if o.type not in ("MESH", "CURVE", "FONT"):
            continue
        o.animation_data_clear()
        o.hide_render = o.get("unit") not in ("tray", "clip", "cell") and not o.name.startswith(
            ("J6 lead", "J7 lead", "Cell")
        )
    cam.animation_data_clear()
    cam.data.animation_data_clear()
    cam.location = V((0, -2, -5)) + V((0.95, -0.28, 2.5)).normalized() * 500
    cam.rotation_euler = V((-0.95, 0.28, -2.5)).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = 155
    s.render.filepath = str(here / "Retention.png")
    b.ops.render.render(write_still=True)


if __name__ == "__main__":
    render_detail()
