"""Double-multiple streamtube model with conventional (Rankine-Froude) or Steiros-Hultmark momentum theory.

Implements Ayati, Steiros, Miller, Duvvuri & Hultmark (2019), Wind Energ. Sci. 4, 653-662 (Eqs. 1-14):
  conventional: C_D = 4a(1-a) (a <= 0.4), U_w = U(1-2a)
  Steiros-Hultmark: C_D = (4/3) a(3-a)/(1+a) (a <= 0.7), U_w = U(1-a)/(1+a)
  both: Glauert-type empirical branch C_D = 0.889 - (0.0203-(a-0.143)^2)/0.6427 above the switch (as published).
Static polars only (no dynamic stall, no flow-curvature correction), per unit span, straight blades.
kappa: 1 with each half normalised by its own inflow speed (physical momentum balance); 4 with U_inf
normalisation for both halves, as fitted in the paper.

Vector form (unambiguous signs): free stream along +x, rotor turning counter-clockwise, blade at azimuth phi
with position R(cos phi, sin phi). Upstream half: phi in (90, 270) deg; the downstream tube at the same lateral
position is pi - phi. Lift acts along W x z_hat (the side of the normal flow component), drag along W.
"""
import math

import numpy as np
from scipy.optimize import brentq

GLAUERT = lambda a: .889-(.0203-(a-.143)**2)/.6427


def momentum_cd(a, theory):
    if theory == 'rf':
        return 4*a*(1-a) if a <= .4 else GLAUERT(a)
    return 4/3*a*(3-a)/(1+a) if a <= .7 else GLAUERT(a)


def wake_speed(U, a, theory):
    return U*(1-2*a) if theory == 'rf' else U*(1-a)/(1+a)


def element(phi, V, omega, R, c, nu, polar):
    """Per unit span, divided by rho/2: (Fx, torque, |W|) for a blade at azimuth phi in local axial speed V."""
    p = np.array([math.cos(phi), math.sin(phi)])*R
    t = np.array([-math.sin(phi), math.cos(phi)])
    n = -p/R
    W = np.array([V, 0.])-omega*R*t
    w = float(np.hypot(*W))
    alpha = math.degrees(math.atan2(W@n, -(W@t)))
    re = min(max(w*c/nu, polar.reynolds[0]), polar.reynolds[-1])   # clamp to the tables, as QBlade does
    co = polar.lookup(alpha, re)
    Wh = W/w
    L = np.array([Wh[1], -Wh[0]])
    F = c*w*w*(co['cl']*L+co['cd']*Wh)
    return F[0], p[0]*F[1]-p[1]*F[0], alpha


def solve_tube(phi, U_in, U_inf, omega, R, c, N, nu, polar, theory, kappa):
    """Induction factor in one streamtube half. Returns (a, solved_flag)."""
    U_ref = U_in if kappa == 1 else U_inf
    width = R*abs(math.cos(phi))

    def g(a):
        Fx, _, _ = element(phi, (1-a)*U_in, omega, R, c, nu, polar)
        cth = kappa*N*Fx/(2*math.pi*width*U_ref**2)
        return cth-momentum_cd(a, theory)
    grid = np.linspace(0., .995, 400)
    vals = [g(a) for a in grid]
    for i in range(len(grid)-1):
        if vals[i] == 0:
            return grid[i], True
        if vals[i]*vals[i+1] < 0:
            return brentq(g, grid[i], grid[i+1], xtol=1e-6), True
    return float(grid[int(np.argmin(np.abs(vals)))]), False


def power_coefficient(polar, tsr, U, R, c, N, nu, theory='sh', kappa=1, n_st=30):
    omega = tsr*U/R
    dphi = math.pi/n_st
    cp, unsolved, negative_wake = 0., 0, 0
    for i in range(n_st):
        phi_u = math.pi/2+(i+.5)*dphi
        a_u, ok_u = solve_tube(phi_u, U, U, omega, R, c, N, nu, polar, theory, kappa)
        U_w = wake_speed(U, a_u, theory)
        if U_w <= 0:
            negative_wake += 1
            U_w = 1e-3*U
        phi_d = math.pi-phi_u
        a_d, ok_d = solve_tube(phi_d, U_w, U, omega, R, c, N, nu, polar, theory, kappa)
        unsolved += (not ok_u)+(not ok_d)
        for phi, V in ((phi_u, (1-a_u)*U), (phi_d, (1-a_d)*U_w)):
            _, tau, _ = element(phi, V, omega, R, c, nu, polar)
            cp += N*dphi/(2*math.pi)*tau*omega/(2*R*U**3)
    return {'cp': cp, 'unsolved_tubes': unsolved, 'negative_wake_tubes': negative_wake, 'n_tubes': 2*n_st}
