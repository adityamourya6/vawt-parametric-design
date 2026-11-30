"""Rotor-level check of the straight DMS against measured UNH-RVAT performance.

Purpose: measure how well the existing development DMS, fed a published
full-angle NACA 0021 polar, reproduces a measured Cp-TSR curve of a real
straight-bladed cross-flow rotor. This is a model-adequacy test, not a fit:
no solver option or polar value is tuned to the measurements.

Experiment: Bachant & Wosnik (2016), https://doi.org/10.3390/en9020073,
data https://github.com/UNH-CORE/RVAT-Re-dep (CC BY 4.0). Tow tank, water.
Rotor: D = H = 1 m, three NACA 0020 blades, chord 0.14 m. Upstream Cp uses
A = D*H and adds measured tare torque; strut/shaft hydrodynamic losses are
inside the measurement and absent from the blade-only DMS.

Known mismatches, all reported rather than corrected:
- polar is NACA 0021 (QBlade sample, Sheldahl-type multi-Re), blades are 0020;
- no blockage, dynamic-stall, flow-curvature or support-drag model;
- the strict DMS releases no Cp when any streamtube cell lacks a unique root.
"""
import csv
import hashlib
import json
import time
from pathlib import Path

import numpy as np

from aero.dms import StraightRotor, straight_dms
from aero.momentum import MODEL, CONTINUOUS_MODEL, CLASSICAL_BUHL_MODEL
from aero.qblade_reference import QBladePolar

DATA = Path('references/aero/unh_rvat_re_dep')
POLAR = Path('output/qblade_reference/20261111/vendor_export/Polars/NACA_0021_MultiRePolar.plr')
OUTPUT = Path('output/rotor_validation/20261120')
ROTOR = StraightRotor(radius_m=.5, height_m=1., chord_m=.14, blade_count=3)
WATER = {'rho_kg_m3': 1000., 'mu_Pa_s': 1e-3}  # upstream processing: rho=1000, nu=1e-6
SPEEDS = ('0.4', '0.6', '0.8', '1.0', '1.2')
CLOSURES = (MODEL, CONTINUOUS_MODEL, CLASSICAL_BUHL_MODEL)
MIN_TSR = .65  # below this the rotor is near stall/standstill; DMS not meaningful


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify_sources():
    manifest = json.loads((DATA/'manifest.json').read_text())
    for name, entry in manifest['files'].items():
        if _sha(DATA/name) != entry['sha256']:
            raise ValueError(f'Reference data hash mismatch: {name}')
    return {'rvat_commit': manifest['commit'], 'polar_sha256': _sha(POLAR)}


def load_curve(speed):
    rows = list(csv.DictReader((DATA/f'Perf-{speed}.csv').open(newline='')))
    curve = []
    for row in rows:
        tsr, cp, unc = (float(row[k]) for k in ('mean_tsr', 'mean_cp', 'exp_unc_cp'))
        if not np.isfinite(tsr) or not np.isfinite(cp):
            raise ValueError('Nonfinite measured point')
        # Some upstream rows (0.4 m/s, TSR >= 2) have a missing mean tow speed.
        # The speed only sets DMS Reynolds number; use nominal and flag it.
        measured = float(row['mean_tow_speed'])
        source = 'measured_mean' if np.isfinite(measured) and measured > 0 else 'nominal_missing_upstream'
        curve.append({'tow_speed_m_s': measured if source == 'measured_mean' else float(speed),
                      'tow_speed_source': source, 'tsr': tsr, 'cp': cp,
                      'cp_expanded_uncertainty': unc if np.isfinite(unc) else None})
    return sorted(curve, key=lambda p: p['tsr'])


def chord_reynolds(speed_m_s, tsr):
    return speed_m_s*tsr*ROTOR.chord_m*WATER['rho_kg_m3']/WATER['mu_Pa_s']


def predict(polar, speed_m_s, tsr, closure, streamtubes=36):
    result = straight_dms(ROTOR, polar, speed_m_s, tsr, rho=WATER['rho_kg_m3'], mu=WATER['mu_Pa_s'],
                          streamtubes=streamtubes, closure_model=closure)
    failed = next((c for c in result['cells'] if c['status'] != 'converged'), None)
    return {'status': result['status'],
            'cp': result['metrics']['cp'] if result['metrics'] else None,
            'first_failed_cell': None if failed is None else
                {'side': failed['side'], 'theta_deg': float(np.degrees(failed['theta_rad'])),
                 'status': failed['status']}}


def summarize(points):
    paired = [p for p in points if p['dms_cp'] is not None]
    peak = max(points, key=lambda p: p['measured_cp'])
    out = {'points': len(points), 'converged_points': len(paired),
           'measured_peak': {'tsr': peak['tsr'], 'cp': peak['measured_cp'],
                             'dms_cp': peak['dms_cp']}}
    if paired:
        err = np.array([p['dms_cp']-p['measured_cp'] for p in paired])
        out.update({'mean_error_cp': float(err.mean()), 'max_abs_error_cp': float(np.abs(err).max()),
                    'rms_error_cp': float(np.sqrt((err**2).mean())),
                    'converged_tsr_range': [min(p['tsr'] for p in paired), max(p['tsr'] for p in paired)]})
    return out


def campaign(output=OUTPUT, speeds=SPEEDS, closures=CLOSURES, streamtubes=36):
    started = time.time()
    identity = verify_sources()
    polar = QBladePolar(POLAR, re_interpolation='log')
    cases = []
    for speed in speeds:
        curve = [p for p in load_curve(speed) if p['tsr'] >= MIN_TSR]
        for closure in closures:
            points = []
            for p in curve:
                pred = predict(polar, p['tow_speed_m_s'], p['tsr'], closure, streamtubes)
                points.append({'tsr': p['tsr'], 'measured_cp': p['cp'],
                               'cp_expanded_uncertainty': p['cp_expanded_uncertainty'],
                               'tow_speed_source': p['tow_speed_source'],
                               'blade_reynolds_omega_r':chord_reynolds(p['tow_speed_m_s'], p['tsr']),
                               'dms_cp': pred['cp'], 'dms_status': pred['status'],
                               'first_failed_cell': pred['first_failed_cell']})
            cases.append({'nominal_tow_speed_m_s': float(speed), 'closure': closure,
                          'summary': summarize(points), 'points': points})
    # Refinement probe at the measured peak of the reference tow speed.
    refinement = []
    peak = max(load_curve('1.0'), key=lambda p: p['cp'])
    for n in (18, 36, 54, 72):
        r = predict(polar, peak['tow_speed_m_s'], peak['tsr'], MODEL, n)
        refinement.append({'streamtubes': n, 'tsr': peak['tsr'], **r})
    result = {'study': 'rvat_dms_rotor_check_v1', 'identity': identity,
              'rotor': vars(ROTOR), 'fluid': WATER, 'polar_reynolds_interpolation': 'log',
              'streamtubes': streamtubes, 'min_tsr': MIN_TSR, 'cases': cases,
              'streamtube_refinement_at_peak': refinement,
              'runtime_s': time.time()-started,
              'scope': 'Blade-only straight DMS vs measured whole-rotor Cp; not a fit; '
                       'no claim about the helical CAD rotor.'}
    output.mkdir(parents=True, exist_ok=True)
    (output/'results.json').write_text(json.dumps(result, indent=1)+'\n')
    return result


def plot(result, output=OUTPUT):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    speeds = sorted({c['nominal_tow_speed_m_s'] for c in result['cases']})
    fig, axes = plt.subplots(1, len(speeds), figsize=(3.4*len(speeds), 3.6), sharey=True)
    styles = {MODEL: ('C1', 'o', 'DMS Ayati/Steiros (default)'),
              CONTINUOUS_MODEL: ('C2', 's', 'DMS Steiros continuous'),
              CLASSICAL_BUHL_MODEL: ('C3', '^', 'DMS classical/Buhl')}
    for ax, speed in zip(np.atleast_1d(axes), speeds):
        cases = [c for c in result['cases'] if c['nominal_tow_speed_m_s'] == speed]
        pts = cases[0]['points']
        unc = [p['cp_expanded_uncertainty'] or 0. for p in pts]
        ax.errorbar([p['tsr'] for p in pts], [p['measured_cp'] for p in pts], yerr=unc,
                    color='k', marker='.', lw=1, capsize=2, label='Measured (UNH-RVAT)')
        for c in cases:
            color, marker, label = styles[c['closure']]
            ok = [p for p in c['points'] if p['dms_cp'] is not None]
            ax.plot([p['tsr'] for p in ok], [p['dms_cp'] for p in ok], marker, color=color,
                    ms=4, mfc='none', label=label)
        ax.set_title(f'U = {speed:g} m/s')
        ax.set_xlabel('TSR'); ax.grid(alpha=.3)
    np.atleast_1d(axes)[0].set_ylabel('Cp')
    np.atleast_1d(axes)[0].legend(fontsize=7, loc='upper left')
    fig.suptitle('UNH-RVAT measured Cp vs blade-only DMS (NACA 0021 polar); missing markers = no converged DMS', fontsize=9)
    fig.tight_layout()
    fig.savefig(output/'comparison.png', dpi=130)
    plt.close(fig)


if __name__ == '__main__':
    plot(campaign())
