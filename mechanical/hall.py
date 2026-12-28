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
    return -total * 1000 * remanence / (4 * pi)


def catches(angle, br=1.30):
    """Far-field dipoles for the eight catches, using the actual hinge transform.
    Positive pole of M1 toward the door PCB (+Z when closed). Body catch N up,
    door catch N toward PCB. Open detent axes follow the 8 degree bevel.
    """
    c, s = cos(radians(angle)), sin(radians(angle))
    total = 0
    def dipole(x,y,z,ny,nz,r,h):
        X,Y,Z=x-33,y+14,z-13
        d2=X*X+Y*Y+Z*Z
        return br*1000*r*r*h/4*(3*Z*(ny*Y+nz*Z)/d2-nz)/(d2**1.5)
    for side in (-1,1):
        total+=dipole(38*side,-42.5,15.55,0,1,3,2)
        total+=dipole(38*side,20*c-.65*s-62.5,20*s+.65*c+17.5,-s,c,3,1.5)
        for deg,dy in [(-8,-.075),(angle-172,-1.925)]:
            u,v=cos(radians(deg)),sin(radians(deg))
            total+=dipole(21*side,dy*u+11*v-62.5,dy*v-11*u+17.5,u,v,4,1.5)
    return total


if __name__ == '__main__':
    # Cross-check the numerical quadrature against the axial cylinder solution.
    def axial(z):
        return z / sqrt(z*z + 4)
    assert abs(field(0) - 650 * (axial(6.35) - axial(5.35))) < .02
    # TI DRV5032FA data sheet section 6.6, worst operate and release thresholds.
    weakest = field(0, 1.25, 1, 1)+catches(0,1.35)
    strongest = max(abs(field(a, b, g)+catches(a,k)) for a in range(20,165) for b in (1.25,1.35) for g in (-1,1) for k in (1.25,1.35))
    print('Nominal mT at 0, 5, 10, 15, 20 degrees:',
          [round(field(a)+catches(a), 3) for a in range(0, 21, 5)])
    print(f'Sampled closed {weakest:.3f} mT, open >=20 degrees {strongest:.3f} mT')
    assert weakest > 4.8 and strongest < .5
