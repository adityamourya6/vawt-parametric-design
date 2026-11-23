"""Rotor power, torque, speed and energy from a power coefficient.

Definitions (the same reference area every tool in this project uses: frontal swept area A = 2 R H):
    P [W]      = Cp * 0.5 * rho * U^3 * A
    omega      = TSR * U / R          [rad/s],   rpm = omega * 60 / (2 pi)
    Q [N m]    = P / omega            (mean shaft torque; Cq = Cp / TSR)
    E [Wh]     = P * hours            (shaft energy at ONE operating point; annual energy needs site wind bins,
                                       an operating rule and drivetrain efficiency: a separate site study)
R is the reference radius used for Cp and TSR (the blade outer radius, reference_geometry.radius_m).
These are the rotor's aerodynamic output at the shaft; generator and drivetrain losses are NOT included.
A negative Cp means the rotor needs power to turn at that speed.
Usage: python -m aero.performance <cp> <tsr> [U=6] [R=0.134] [H=0.41]
"""
import math
import sys

RHO = 1.225


def rotor_output(cp, tsr, U=6., R=.134, H=.41, rho=RHO, hours=None):
    area = 2*R*H
    p_wind = .5*rho*U**3*area
    power = cp*p_wind
    omega = tsr*U/R
    out = {'cp': cp, 'tsr': tsr, 'wind_m_s': U, 'area_m2': area, 'wind_power_w': p_wind, 'power_w': power,
           'omega_rad_s': omega, 'rpm': omega*60/(2*math.pi), 'torque_nm': power/omega, 'cq': cp/tsr}
    if hours is not None:
        out['shaft_energy_wh'] = power*hours      # constant operating point only; AEP needs site wind + controller
    return out


def ripple_torque(dcq, U=6., R=.134, H=.41, rho=RHO):
    """Peak-to-peak torque [N m] from the ripple coefficient dCq = (Qmax - Qmin) / (0.5 rho U^2 2RH R)."""
    return dcq*.5*rho*U**2*2*R*H*R


if __name__ == '__main__':
    a = [float(x) for x in sys.argv[1:]]
    r = rotor_output(*a)
    print('\n'.join(f'{k:>14}: {v:.5g}' for k, v in r.items()))
