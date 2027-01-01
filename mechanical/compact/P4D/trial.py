"""In P4D.blend, crop actual tray features for the trial bed."""

import sys
from pathlib import Path

import bpy as b

sys.path.insert(0, str(Path(__file__).resolve().parent))
from solids import export, merge, solid

O = b.data.objects


def coupon(name, p, d):
    trial = O["P4D tray"].copy()
    trial.data = trial.data.copy()
    trial.name = "P4D trial " + name
    b.context.scene.collection.objects.link(trial)
    merge(trial, solid("Cut", p, d, 0), "INTERSECT")
    export(trial)


coupon("saddle", (0, -34, -8), (49, 15, 17))
coupon("gauge", (0, 33, -8), (37, 27, 17))
export(solid("P4D gauge dummy", (0, 0, 0), (25.7, 20.3, 1.6), 0.07))
export(solid("P4D pack section", (0, 0, 0), (36, 14, 7), 0.2))
