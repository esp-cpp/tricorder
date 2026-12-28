"""Convert local effects to the format required by main/wave.hpp."""
import argparse
import array
import pathlib
import subprocess
import sys
import wave

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("source", type=pathlib.Path, help="Directory containing the source clips")
parser.add_argument("--ffmpeg", default="ffmpeg")
args = parser.parse_args()
root = pathlib.Path(__file__).resolve().parents[1]
output = root / "build" / "effects"
output.mkdir(parents=True, exist_ok=True)
# Keep the original short key tick for rapid control input.
mapping = {"boot": "_open", "save": "6", "back": "5", "alarm": "9", "scan": "8", "playback": "2"}


def write(name, data):
    with wave.open(str(output / name), "wb") as f:
        f.setparams((1, 2, 24000, 0, "NONE", "NONE"))
        f.writeframes(data)


preview = bytearray()
for cue, suffix in mapping.items():
    source = args.source / f"tng_tricorder{suffix}.mp3"
    raw = subprocess.check_output([args.ffmpeg, "-v", "error", "-i", str(source),
                                   "-ac", "1", "-ar", "24000", "-f", "s16le", "-"])
    samples = array.array("h", raw)
    if sys.byteorder != "little":
        samples.byteswap()
    peak = max(map(abs, samples), default=0)
    if not peak:
        raise ValueError(f"Empty or silent effect: {source}")
    # Match peak levels, with 6 dB headroom and 4 ms ramps at the cuts.
    for i, v in enumerate(samples):
        fade = min(i, len(samples) - 1 - i, 96) / 96
        samples[i] = round(v * (16384 / peak) * fade)
    if sys.byteorder != "little":
        samples.byteswap()
    write(cue + ".wav", samples.tobytes())
    if preview:
        preview.extend(bytes(12000))
    preview.extend(samples.tobytes())
    print(f"{cue:10} {len(samples) / 24000:.2f} s  {source.name}")
write("preview.wav", preview)
