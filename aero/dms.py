"""Straight-blade DMS development solver; actual-CAD release is unavailable.

Uses the published corrected actuator closure with separately paired up/down
streamtubes. All runs remain development-only until matched rotor validation.
"""
from dataclasses import dataclass
import numpy as np
from scipy.optimize import brentq
from aero.blade_element import relative_velocity, section_load, shaft_torque
from aero.metrics import mean_performance
from aero.momentum import actuator_state, MODEL, CONTINUOUS_MODEL
from aero.polars import PolarUnavailable


def solve_induction(thrust_coefficient, a_max=.95, tolerance=1e-8, closure_model=MODEL):
    """Find all bracketed roots; never bracket across the closure's branch jump.

    A finite scan can miss even-multiplicity/closely-spaced roots. It is a
    development root selector, not proof of global uniqueness or stability.
    """
    if not 0 < a_max < 1 or not 0 < tolerance < .01:
        raise ValueError('Invalid induction domain/tolerance')
    actuator_state(0., closure_model)
    evaluations = 0
    def residual(a):
        nonlocal evaluations
        evaluations += 1
        value = thrust_coefficient(float(a))-actuator_state(float(a), closure_model)['thrust_coefficient']
        if not np.isfinite(value): raise ValueError('Nonfinite induction residual')
        return float(value)
    roots = []
    try:
        # Keep the same scan nodes for matched closure experiments. Splitting
        # a continuous model here is harmless and avoids a scan-density confound.
        intervals = [(0., min(.7, a_max))]
        if a_max > .7: intervals.append((np.nextafter(.7, 1.), a_max))
        for lower, upper in intervals:
            grid = np.linspace(lower, upper, 17); values = [residual(a) for a in grid]
            for i, (a, value) in enumerate(zip(grid, values)):
                if abs(value) <= tolerance: roots.append(float(a))
                if i and value*values[i-1] < 0:
                    root = brentq(residual, grid[i-1], a, xtol=1e-12, maxiter=100)
                    if abs(residual(root)) <= tolerance: roots.append(float(root))
        unique = []
        for root in sorted(roots):
            if not unique or abs(root-unique[-1]) > 1e-7: unique.append(root)
        if len(unique) != 1:
            return {'status': 'no_root' if not unique else 'ambiguous_roots',
                'induction': None, 'roots': unique, 'evaluations': evaluations,
                'domain': [0., a_max], 'reason': 'Exactly one bracketed residual-qualified root required'}
        root = unique[0]
        return {'status': 'converged', 'induction': root, 'residual': residual(root),
            'roots': unique, 'evaluations': evaluations, 'domain': [0., a_max]}
    except PolarUnavailable as error:
        return {'status': 'polar_unavailable', 'induction': None, 'evaluations': evaluations, 'reason': str(error)}


@dataclass(frozen=True)
class StraightRotor:
    radius_m: float
    height_m: float
    chord_m: float
    blade_count: int

    def validate(self):
        if not np.all(np.isfinite([self.radius_m, self.height_m, self.chord_m])) or min(self.radius_m, self.height_m, self.chord_m) <= 0:
            raise ValueError('Positive finite SI rotor dimensions required')
        if type(self.blade_count) is not int or self.blade_count < 1:
            raise ValueError('Positive integer blade count required')


def straight_dms(rotor, polars, wind_m_s, tsr, rho=1.225, mu=1.81e-5,
                 streamtubes=30, loading_factor=1., a_max=.95, closure_model=MODEL):
    """Tangent chord opposite positive motion, +Y span; wind +X; blade-only.

    loading_factor multiplies both mean actuator loading and mean torque.
    It is explicit to expose literature kappa ambiguity, never a fitted default.
    The default 1 is the direct blade-passage duty factor; the cited paper uses 4.
    """
    rotor.validate()
    if not np.all(np.isfinite([wind_m_s, tsr, rho, mu, loading_factor])) or min(wind_m_s, tsr, rho, mu, loading_factor) <= 0:
        raise ValueError('Positive finite operating inputs required')
    if type(streamtubes) is not int or streamtubes < 4:
        raise ValueError('At least four streamtubes required')
    omega = tsr*wind_m_s/rotor.radius_m
    actuator_state(0., closure_model)
    identity = {'model': 'straight_dms_development_v1', 'closure': closure_model,
        'streamtubes': streamtubes, 'loading_factor': loading_factor, 'a_max': a_max,
        'closure_scope': 'Uncorrected continuous relation; omits empirical high-induction wake-unsteadiness correction' if closure_model == CONTINUOUS_MODEL else 'Published piecewise empirical correction; branch jump retained'}
    theta = (np.arange(streamtubes)+.5)*np.pi/streamtubes
    cells = []; torque = 0.; thrust = 0.
    for angle in theta:
        inlet = float(wind_m_s)
        for side, x_sign in [('upstream', -1), ('downstream', 1)]:
            r = rotor.radius_m*np.array([x_sign*np.sin(angle), 0., np.cos(angle)])
            # Chord opposite the local positive tangential blade velocity.
            ec = np.array([np.cos(angle), 0., -x_sign*np.sin(angle)])
            en = -r/rotor.radius_m
            def load(a):
                velocity = inlet*(1.-a)
                w = relative_velocity(r, omega, [velocity,0.,0.])
                alpha = float(np.degrees(np.arctan2(w@en, w@ec)))
                re = float(rho*np.linalg.norm(w)*rotor.chord_m/mu)
                polar = polars.lookup(alpha, re)
                result = section_load(w, ec, en, rotor.chord_m, rho, mu, polar['cl'], polar['cd'])
                return result, alpha, re
            def loading(a):
                result, _, _ = load(a)
                # Mean blade passage N*dtheta/(2*pi), projected cell area
                # R*sin(theta)*dtheta per unit height; dtheta cancels.
                return loading_factor*rotor.blade_count*result['force_per_span_N_m'][0]/(
                    np.pi*rho*rotor.radius_m*np.sin(angle)*inlet**2)
            root = solve_induction(loading, a_max=a_max, closure_model=closure_model)
            cell = {'theta_rad': float(angle), 'side': side, 'inlet_m_s': inlet, **root}
            cells.append(cell)
            if root['status'] != 'converged':
                return {**identity, 'status': 'incomplete',
                    'metrics': None, 'cells': cells, 'reason': 'Failed induction/polar cell; no partial performance released',
                    'actual_design_eligible': False, 'aerodynamic_validated': False}
            a = root['induction']; result, alpha, re = load(a)
            force = result['force_per_span_N_m']*rotor.height_m
            q = shaft_torque(force, r)  # Cm unavailable: explicitly omitted.
            weight = loading_factor*rotor.blade_count/(2*streamtubes)
            torque += weight*q; thrust += weight*force[0]
            state = actuator_state(a, closure_model)
            wake = inlet*state['wake_speed_ratio']
            cell.update({'disk_speed_m_s': inlet*(1.-a), 'wake_speed_m_s': wake,
                'uncorrected_high_induction': state['uncorrected_high_induction'],
                'alpha_deg': alpha, 'reynolds': re, 'blade_torque_Nm': q,
                'blade_force_x_N': float(force[0])})
            inlet = wake
    metrics = mean_performance(torque, omega, wind_m_s, rho,
        2*rotor.radius_m*rotor.height_m, rotor.radius_m, 'straight_rotor_diameter_times_active_height')
    return {**identity, 'status': 'converged',
        'metrics': metrics, 'mean_thrust_N': thrust, 'cells': cells,
        'streamtubes': streamtubes, 'loading_factor': loading_factor, 'a_max': a_max,
        'actual_design_eligible': False, 'aerodynamic_validated': False,
        'scope': 'Straight-blade development calculation. No matched rotor experiment/QBlade comparison yet. Midpoint streamtube quadrature; fixed no-expansion pairing; no tip, dynamic-stall, curvature, support or pitching-moment corrections. No validated unsteady ripple.'}
