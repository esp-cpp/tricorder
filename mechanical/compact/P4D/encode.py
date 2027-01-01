"""Reflect 151 forward frames without duplicating either endpoint."""

import sys
from pathlib import Path
from subprocess import PIPE, Popen, run

here = Path(__file__).resolve().parent
out = here.parents[2] / "renders"
out.mkdir(exist_ok=True)
mp4 = out / "P4D-exploded-loop.mp4"
ff = sys.argv[1]
with Popen(
    [
        ff,
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-framerate",
        "24",
        "-f",
        "image2pipe",
        "-vcodec",
        "png",
        "-i",
        "-",
        "-vf",
        "format=yuv420p",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "15",
        "-movflags",
        "+faststart",
        str(mp4),
    ],
    stdin=PIPE,
) as p:
    for i in [*range(1, 152), *range(150, 1, -1)]:
        p.stdin.write((here / "frames" / f"{i:04}.png").read_bytes())
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("FFmpeg could not encode the MP4")
run(
    [
        ff,
        "-loglevel",
        "error",
        "-y",
        "-i",
        str(mp4),
        "-vf",
        "fps=12,scale=640:480:flags=lanczos",
        "-quality",
        "81",
        "-loop",
        "0",
        str(mp4.with_suffix(".webp")),
    ],
    check=True,
)
mp4.with_suffix(".html").write_text(
    """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>P4D · Exploded view</title><style>body{background:#091421;margin:0;display:grid;place-items:center;height:100dvh}video{max-height:100dvh;max-width:100vw}</style><video autoplay muted loop controls playsinline aria-label="Compact P4D opens, separates into subassemblies and closes again" src="P4D-exploded-loop.mp4"></video></html>""",
    encoding="utf-8",
)
