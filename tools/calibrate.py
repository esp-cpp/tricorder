"""Fit the square preview's pinhole model from zone,mm,u,v observations.

The axes are parallel. Fit both focal lengths and principal point, testing all
eight rotations/reflections. Hold the measured physical baseline fixed.
"""
import argparse
import csv
import math
from statistics import mean


def fit_axis(rays, pixels):
    a, b = mean(rays), mean(pixels)
    spread = sum((x-a)**2 for x in rays)
    if spread < 1e-6:
        raise ValueError("Use zones spread across both dimensions")
    f = sum((x-a)*(u-b) for x, u in zip(rays, pixels)) / spread
    return f, b-f*a


def fit(samples, baseline=(18., 0., -3.6)):
    tx, ty, tz = baseline
    if len(samples) < 8:
        raise ValueError("Collect at least eight observations at two or more distances")
    for zone, d, u, v in samples:
        if not (zone in range(64) and 0 < d <= 4000 and d+tz > 1
                and 0 <= u < 240 and 0 <= v < 240):
            raise ValueError(f"Invalid observation {(zone,d,u,v)}")
    if max(p[1] for p in samples) < 1.5*min(p[1] for p in samples):
        raise ValueError("Use distinct near and far targets")
    choices = []
    for mirror in (False, True):
        for turns in range(4):
            xs, ys = [], []
            for zone, d, _, _ in samples:
                c, r = zone%8-3.5, zone//8-3.5
                if mirror:
                    c = -c
                for _ in range(turns):
                    c,r = -r,c
                xs.append((d*math.tan(math.radians(c*45/8))+tx)/(d+tz))
                ys.append((d*math.tan(math.radians(r*45/8))+ty)/(d+tz))
            fx, cx = fit_axis(xs, [p[2] for p in samples])
            fy, cy = fit_axis(ys, [p[3] for p in samples])
            if min(fx,fy) <= 0 or not (0 < cx < 240 and 0 < cy < 240):
                continue
            errors = [math.hypot(x*fx+cx-u, y*fy+cy-v)
                      for x,y,(_,_,u,v) in zip(xs,ys,samples)]
            choices.append((math.sqrt(mean(e*e for e in errors)), max(errors),
                            turns, mirror, fx, fy, cx, cy))
    choices.sort()
    if not choices or (len(choices)>1 and choices[1][0]-choices[0][0] < 1):
        raise ValueError("Ambiguous alignment. Collect more off-diagonal measurements")
    return choices[0]


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv')
    parser.add_argument('--baseline',type=float,nargs=3,default=(18,0,-3.6),metavar=('X','Y','Z'))
    args=parser.parse_args()
    with open(args.csv,encoding='utf-8-sig',newline='') as f:
        samples=[(int(p['zone']),float(p['mm']),float(p['u']),float(p['v']))
                 for p in csv.DictReader(f)]
    rms,worst,turns,mirror,fx,fy,cx,cy=fit(samples,args.baseline)
    print(f'RMS {rms:.2f} px, maximum {worst:.2f} px')
    if worst>10:
        print('Check outliers and alignment before using this fit.')
    tx,ty,tz=args.baseline
    print('static constexpr Registration calibration{')
    print(f'    .fx={fx:.4f}f, .fy={fy:.4f}f, .cx={cx:.4f}f, .cy={cy:.4f}f,')
    print(f'    .tx={tx:.4f}f, .ty={ty:.4f}f, .tz={tz:.4f}f,')
    print(f'    .turns={turns}, .mirror={str(mirror).lower()}'+'};')
