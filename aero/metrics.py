"""Signed mean performance with explicit SI reference definitions."""
import numpy as np


def periodic_mean(phase_rad, values):
    """Closed periodic trapezoid; phases are unique, sorted and endpoint-free."""
    phase = np.asarray(phase_rad, dtype=float); data = np.asarray(values, dtype=float)
    if phase.ndim != 1 or data.shape != phase.shape or len(phase) < 3:
        raise ValueError('At least three matching phase/value samples required')
    if not np.all(np.isfinite(phase)) or not np.all(np.isfinite(data)):
        raise ValueError('Finite phase and load samples required; missing loads cannot be averaged')
    if phase[0] < 0 or phase[-1] >= 2*np.pi or np.any(np.diff(phase) <= 0):
        raise ValueError('Sorted unique phases in [0, 2pi), without repeated endpoint, required')
    return float(np.trapezoid(np.r_[data, data[0]], np.r_[phase, phase[0]+2*np.pi])/(2*np.pi))


def mean_performance(torque_about_minus_y_Nm, signed_omega_rad_s, wind_m_s,
                     rho_kg_m3, area_m2, radius_m, reference_definition):
    numbers = np.asarray([torque_about_minus_y_Nm, signed_omega_rad_s,
        wind_m_s, rho_kg_m3, area_m2, radius_m], dtype=float)
    if not np.all(np.isfinite(numbers)) or min(wind_m_s, rho_kg_m3, area_m2, radius_m) <= 0:
        raise ValueError('Finite torque/omega and positive SI fluid/reference quantities required')
    if not isinstance(reference_definition, str) or not reference_definition.strip():
        raise ValueError('Explicit reference definition required')
    q, omega, wind, rho, area, radius = map(float, numbers)
    power = omega*q
    cq = q/(.5*rho*area*wind**2*radius)
    cp = power/(.5*rho*area*wind**3)
    tsr = omega*radius/wind
    return {'mean_torque_about_minus_y_Nm': q, 'signed_omega_rad_s': omega,
        'signed_tsr_relative_to_positive_CAD_phase': tsr, 'mean_power_W': power,
        'cp': cp, 'cq_about_minus_y': cq, 'cp_minus_signed_tsr_cq': cp-tsr*cq,
        'reference': {'wind_m_s': wind, 'rho_kg_m3': rho, 'area_m2': area,
            'radius_m': radius, 'definition': reference_definition},
        'scope': 'Algebraic mean metrics only; no induction, aerodynamic or unsteady-ripple validation'}
