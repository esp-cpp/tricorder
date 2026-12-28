"""FFC neutral axis in YZ. Free length measured between board faces."""
import math,cmath
P=-62.5+17.5j
A=-45.72+1.6j
B=-73.81+8.5j
def turn(z,deg):
    return P+(z-P)*cmath.exp(-1j*math.radians(deg))
def cubic(a,b,c,d):
    return [a*(1-t)**3+3*b*(1-t)**2*t+3*c*t*t*(1-t)+d*t**3 for t in (j/32 for j in range(33))]
# Two tangent cubic segments with fitted handles at ten-degree intervals.
# Values in mm and radians. Interpolate handles and rescale to the free span.
KNOTS=[
    (19.611, 5.31, 2.61, 13.789, 2.297, -11.578, -0.581),
    (19.463, 6.158, 2.245, 12.543, 1.841, -10.542, -0.625),
    (17.637, 6.637, 3.185, 12.344, 2.112, -9.811, -0.629),
    (17.025, 6.953, 2.883, 11.625, 1.967, -8.849, -0.599),
    (16.531, 7.099, 3.244, 10.451, 2.083, -8.341, -0.501),
    (15.505, 7.529, 3.449, 9.573, 2.216, -7.903, -0.515),
    (15.134, 8.026, 3.16, 9.06, 2.071, -6.91, -0.48),
    (15.828, 9.88, 3.382, 7.486, 1.366, -5.616, -0.615),
    (14.286, 9.35, 3.093, 6.985, 1.823, -5.785, -0.475),
    (12.1, 10.001, 3.567, 7.118, 2.368, -5.711, -0.307),
    (12.408, 9.778, 3.629, 6.968, 2.425, -4.686, -0.387),
    (11.375, 9.799, 4.803, 7.449, 2.625, -4.359, -0.221),
    (10.283, 8.987, 5.139, 7.064, 2.355, -4.056, -0.325),
    (10.166, 9.02, 5.213, 7.462, 1.373, -3.484, -0.329),
    (9.757, 8.853, 5.313, 6.76, 2.075, -3.35, -0.259),
    (9.655, 8.752, 5.346, 6.385, 2.19, -3.059, -0.247),
    (8.897, 9.031, 5.744, 7.112, 1.516, -2.689, -0.244),
    (7.943, 8.86, 5.478, 6.3, 1.336, -2.604, -0.281),
    (8.236, 9.706, 6.051, 6.899, 1.251, -2.131, -0.224),
]
def run(deg,span=44.4):
    v=cmath.exp(-1j*math.radians(deg)/2)
    D=turn(B,deg)
    i=min(17,deg//10)
    a,b,c,e,x,y,t=[u+(deg/10-i)*(w-u) for u,w in zip(KNOTS[i],KNOTS[i+1])]
    m=P+(x+y*1j)*v
    h=v*cmath.exp(t*1j)
    lo,hi=.9,1.1
    for _ in range(13):
        r=(lo+hi)/2
        path=cubic(A,A+1j*a*r,m+b*h*r,m)+cubic(m,m-c*h*r,D+1j*e*r*v*v,D)[1:]
        if sum(abs(a-b) for a,b in zip(path,path[1:]))<span:lo=r
        else:hi=r
    return path
def radius(path):
    return min(abs((b-a)*(c-b)*(c-a))/(2*abs(((b-a)*(c-a).conjugate()).imag)+1e-10) for a,b,c in zip(path,path[1:],path[2:]))
if __name__=='__main__':
    paths=[run(d) for d in range(16,181)]
    assert all(abs(sum(abs(a-b) for a,b in zip(path,path[1:]))-44.4)<.01 for path in paths)
    print('Minimum sampled radius, mm:',min(map(radius,paths)))
