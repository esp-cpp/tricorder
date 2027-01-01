"""P3 moving flex, board-edge strain relief and connector envelopes."""

import cmath
import csv
import math
from pathlib import Path

here = Path(__file__).resolve().parent
P = -59.96 + 17.5j
A = -49.45 + 2.5j
B = -66.15 + 9.4j


def table(length):
    with (here / f"angles{length}.csv").open() as f:
        return [list(map(float, r)) for r in csv.reader(f)]


angles = table(51)
STEP = 35 / 40


def run(deg):
    t = angles[deg - 16]
    path = [A]
    for a, b in zip(t, t[1:]):
        path.append(path[-1] - STEP * cmath.exp(0.5j * (a + b)))
    target = P + (B - P) * cmath.exp(-1j * math.radians(deg))
    assert abs(path[-1] - target) < 0.002
    path[-1] = target
    return path


def install(main, door, save, *, box, boolean):
    """Build the connector assemblies with caller-supplied geometry operations.

    box(name, center, dimensions, finish, radius=0) returns a solid in mm.
    boolean(target, tool, operation) edits target and consumes tool.
    save(shoe) receives each printable strain-relief shoe in board coordinates.
    See P4D/connectors.py for the Blender implementation.
    """

    for group, name, sign, edge, end, z in [
        (main, "J10", -1, -48.26, A.real, 1.6),
        (door, "J1", 1, -67.46, B.real, 8.5),
    ]:
        mouth = end - sign * 4
        # Max housing width and height. Slot and latch are simplified.
        base = box(
            name + " Molex 200528-0040",
            (0, mouth - sign * 2.4, z + 1.05),
            (9.4, 4.8, 2.1),
            "light",
            0.14,
        )
        boolean(
            base,
            box("Socket", (0, mouth - sign * 1.95, z + 0.9), (5.2, 4.3, 0.42), "black"),
            "DIFFERENCE",
        )
        group.append(base)
        group.append(
            box(name + " lock", (0, mouth - sign * 1.9, z + 2.18), (7.55, 3.3, 0.16), "black", 0.05)
        )
        for x in (-4.3, 4.3):
            group.append(
                box(
                    name + " hold down",
                    (math.copysign(5.02, x), mouth - sign * 2.4, z + 0.19),
                    (0.6, 1.3, 0.38),
                    "metal",
                    0.04,
                )
            )
        group.append(box(name + " reinforced end", (0, mouth, z + 0.9), (5, 8, 0.3), "gold", 0.05))
        # Bond a stepped shoe to the rear solder mask. Its toe is flush with
        # the component face. The compliant top pad spans the edge joint.
        toe = end - sign * 0.45
        start = edge - sign * 4.5
        shoe = box(
            "P3 " + name + " shoe",
            (0, (start + toe) / 2, z - 2.35),
            (7, abs(toe - start), 1.1),
            "body",
            0.1,
        )
        root = edge + sign * 0.18
        boolean(
            shoe,
            box("Riser", (0, (root + toe) / 2, z - 0.98), (7, abs(toe - root), 1.96), "body", 0.1),
            "UNION",
        )
        save(shoe)
        group.append(shoe)
        group.append(
            box(name + " rear PSA", (0, edge - sign * 2.3, z - 1.7), (6.6, 4.25, 0.2), "mint")
        )
        group.append(
            box(
                name + " top PSA",
                (0, mouth + sign * 1.95, z + 0.375),
                (4.8, 2.9, 0.75),
                "mint",
                0.04,
            )
        )
