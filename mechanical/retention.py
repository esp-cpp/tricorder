"""Ideal coaxial magnet pull at the mechanical stops. No steel or offset.
Integrate the four pole-face interactions. Use rotational symmetry to
eliminate one azimuth. Inputs mm, remanence tesla, output newtons per pair.
"""
from math import pi, cos

def pull(radius,h1,h2,gap,br=1.3,n=32):
    dr=radius/n
    da=2*pi/(8*n)
    angles=[cos((k+.5)*da) for k in range(4*n)]
    radii=[(k+.5)*dr for k in range(n)]
    planes=[(gap,1),(gap+h1,-1),(gap+h2,-1),(gap+h1+h2,1)]
    total=0
    for a in radii:
        for b in radii:
            sep=[a*a+b*b-2*a*b*c for c in angles]
            for z,sign in planes:
                total+=sign*a*b*z*sum((x+z*z)**(-1.5) for x in sep)
    return br**2/(4*pi*4e-7*pi)*1e-6*(2*pi*dr*dr*2*da)*total

if __name__=='__main__':
    # Example door mass and horizontal center of gravity. Replace with measurements.
    weight=.120*9.81*.045
    print(f'120 g door at 45 mm requires {weight:.3f} N m')
    for label,geometry,arm in [('open',(4,1.5,1.5,.35),.011),
                               ('closed',(3,2,1.5,.85),.020)]:
        f=pull(*geometry)
        assert abs(f-pull(*geometry,n=48))<.02*f
        print(f'{label}: {f:.2f} N per pair, two pairs {2*f*arm:.3f} N m')
        worst=pull(*geometry[:3],geometry[3]+.3,1.25)
        print(f'  Extra 0.30 mm gap at 1.25 T: {2*worst*arm:.3f} N m')
        assert 2*worst*arm>weight
