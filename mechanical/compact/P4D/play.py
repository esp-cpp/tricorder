"""Use the audited CAD. Probe axial play in 0.025 mm increments with a small normal inset."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import cell, gauge, keepers, main, stationary, tray, tree, wires
from mathutils import Vector


def stop(o, axis, sign, targets, steps=80):
    for i in range(steps + 1):
        delta = Vector((0, 0, 0))
        delta[axis] = i * 0.025 * sign
        test = tree(o, delta, 0.012)
        for other in targets:
            if other != o and test.overlap(stationary[other]):
                return (round(i * 0.025, 3), other.name)
    return (float("inf"), "none")


for part in keepers + [gauge, cell]:
    hits = [
        stop(part, i, d, [tray, cell, gauge, main, *keepers]) for i in range(3) for d in [-1, 1]
    ]
    print(part.name, "contacts", hits, flush=True)
# Displace the six lead bodies laterally. Ignore connections to their own terminals.
for part in wires:
    if not part.name.startswith(("J6 lead", "J7 lead")):
        continue
    targets = [*keepers, tray, *[o for o in wires if o != part]]
    hits = [stop(part, i, d, targets, 20) for i in range(3) for d in [-1, 1]]
    print(part.name, "first <=0.5", min(hits), flush=True)

    assert min(hits)[0] > 0.5, (part.name, hits)
