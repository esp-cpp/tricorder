import math
import runpy
from pathlib import Path

fit = runpy.run_path(str(Path(__file__).resolve().parents[1]/'tools/calibrate.py'))['fit']
samples=[]
for d in (300,1200):
    for i in (9,12,17,21,26,35,38,49,53,54):
        # Mirrored then rotated clockwise. Simulate unequal focal lengths.
        x=math.tan(math.radians((3.5-i//8)*5.625))
        y=math.tan(math.radians((3.5-i%8)*5.625))
        samples.append((i,d,118+211*(x*d+18)/(d-3.6),121+222*y*d/(d-3.6)))
rms,maximum,turns,mirror,*coeffs=fit(samples)
assert maximum < 1e-6 and turns==1 and mirror
assert all(abs(a-b)<1e-6 for a,b in zip(coeffs,[211,222,118,121]))
for invalid in ([],samples[:10],samples+[(65,1200,23,40)]):
    try:
        fit(invalid)
    except ValueError:
        continue
    raise AssertionError('bad observations accepted')
print('Passed registration fit and input validation')
