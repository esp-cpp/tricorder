"""Estimate normal field at U5 from M1 using two uniformly charged disc faces.
All lengths are mm. Angles are measured from the closed stop. This free-space
model omits ferromagnetic hardware, the speaker and Hall die position error.
"""
from math import cos, sin, radians, pi, sqrt

# Midpoint integration over a 4 mm diameter pole face.
rings, sectors = 16, 48
samples = []
for i in range(rings):
    r = 2 * (i + .5) / rings
    area = r * (2 / rings) * (2 * pi / sectors)
    for j in range(sectors):
        phi = 2 * pi * (j + .5) / sectors
        samples.append((r * cos(phi), r * sin(phi), area))


def field(angle, remanence=1.30, gap_error=0, lateral_error=0):
    """Normal component in mT. Remanence is an assumed value in tesla."""
    c, s = cos(radians(angle)), sin(radians(angle))
    total = 0
    for sign in (-1, 1):
        dz = 1.35 + sign * .5  # magnet face relative to hinge, closed
        for x, y, area in samples:
            dy = 48.5 + y
            Y = dy * c - dz * s - 48.5
            Z = dy * s + dz * c + 4.5 + gap_error
            d2 = (x + lateral_error)**2 + Y*Y + Z*Z
            total += sign * area * Z / (d2 * sqrt(d2))
    return abs(total) * 1000 * remanence / (4 * pi)


if __name__ == '__main__':
    # Cross-check the numerical quadrature against the axial cylinder solution.
    def axial(z):
        return z / sqrt(z*z + 4)
    assert abs(field(0) - 650 * (axial(6.35) - axial(5.35))) < .02
    # TI DRV5032FA data sheet section 6.6, worst operate and release thresholds.
    weakest = field(0, 1.25, 1, 1)
    strongest = max(field(a, 1.35, -1) for a in range(20, 181))
    print('Nominal mT at 0, 5, 10, 15, 20 degrees:',
          [round(field(a), 3) for a in range(0, 21, 5)])
    print(f'Sampled closed {weakest:.3f} mT, open >=20 degrees {strongest:.3f} mT')
    assert weakest > 4.8 and strongest < .5
