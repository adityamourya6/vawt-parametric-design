import numpy as np
from aero import rotor3d_geometry as g
def check(name, blades):
    out=[]
    for b, secs in enumerate(blades):
        for P in (secs[0], secs[len(secs)//2], secs[-1]):
            xz = P[:, [0, 2]]
            c = xz.mean(0)
            # chord ends: farthest pair approx: LE = point farthest from TE; TE = first point (contour starts at TE)
            te = (xz[0]+xz[-1])/2
            le = xz[np.argmax(((xz-te)**2).sum(1))]
            v = np.array([c[1], -c[0]])          # omega*y_hat x r, in (x,z), for omega>0 about +y
            out.append(float(np.dot(le-te, v)/np.linalg.norm(le-te)/np.linalg.norm(v)))
    print(name, 'cos(LE dir, motion dir) min/max:', round(min(out),3), round(max(out),3))
check('cheng_sharp', g.cheng_blades_sharp())
for d in ('doe1105base','doe1105c02','doe1105c08'):
    check(d, g.design_blades(d, sharp=True))
