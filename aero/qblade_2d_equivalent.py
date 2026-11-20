"""QBlade 2D-equivalent counterparts of the SU2 2D rotor cases (tall straight blades, mid-span Cp).

Preregistration: output/su2_rotor2d/20261120/PREREGISTRATION.md
"""
import json
import math
import shutil
import sys
from pathlib import Path

import numpy as np

from aero import rvat_qblade as rq
from aero.qblade_geometry_probe import read_results
from aero.su2_rotor_campaign import CASES, RE, OUTPUT as SU2_OUTPUT

OUTPUT = SU2_OUTPUT/'qblade'
CHORD, ASPECT, PANELS, REVS, NU, RHO = 1., 30., 30, 24, 1.5e-5, 1.225


def case_setup(name):
    spec = CASES[name]
    radius = CHORD/spec['c_over_r']
    speed = RE*NU/CHORD/spec['tsr']        # omega R c / nu = RE
    stations = [(z, CHORD, radius, spec['pitch_deg'], 0., .25) for z in (0., ASPECT*CHORD)]
    return spec, radius, speed, stations


def run(name):
    spec, radius, speed, stations = case_setup(name)
    folder = OUTPUT/name
    if (folder/'summary.json').exists():
        return json.loads((folder/'summary.json').read_text())
    case = rq.write_case(folder, spec['tsr'], speed=speed, dynstall='oye', dphi_deg=5., revolutions=REVS,
                         panels=PANELS, stations=stations, blades=3, rho=RHO, nu=NU, radius_ref=radius,
                         store_blade=True)
    status = rq.run_case(folder, timeout=7200)
    summary = {'name': name, 'status': status, **analyse(folder, case, radius)}
    (folder/'summary.json').write_text(json.dumps(summary, indent=1)+'\n')
    (folder/'results.txt').unlink(missing_ok=True)
    for sub in ('Polars', 'Airfoils'):
        shutil.rmtree(folder/sub, ignore_errors=True)
    print(json.dumps({k: summary[k] for k in ('name', 'cp2d_last3', 'cp2d_change', 'torque_consistency')}), flush=True)
    return summary


def analyse(folder, case, radius, arm=None):
    """radius: Cp/TSR reference radius; arm: torque arm of the panels (default = radius)."""
    arm = arm or radius
    head, data = read_results(folder/'results.txt')
    col = {h: i for i, h in enumerate(head)}
    n = case['steps_per_rev']
    omega = case['tsr']*case['speed_m_s']/radius
    mid = [PANELS//2-1, PANELS//2]
    ft = lambda b, k: data[:, col[f'Tangential~Force~BLD_{b}~PAN_{k}~[N/m]']]
    height = lambda b, k: data[:, col[f'Height~BLD_{b}~PAN_{k}~[m]']]
    # 2D torque per metre at mid-span: average the two central panels, sum over blades.
    q2d = sum(np.mean([ft(b, k) for k in mid], axis=0) for b in (1, 2, 3))*arm
    cp2d = q2d*omega/(.5*RHO*case['speed_m_s']**3*2*radius)
    # Consistency: integrate all panels (equal heights) and compare with QBlade's rotor torque.
    dz = ASPECT*CHORD/PANELS
    q_int = sum(ft(b, k) for b in (1, 2, 3) for k in range(PANELS))*arm*dz
    q_rep = data[:, col['Momentary~Aerodynamic~Torque~[Nm]']]
    last, prev = slice(-3*n, None), slice(-6*n, -3*n)
    per_rev = [float(cp2d[i*n:(i+1)*n].mean()) for i in range(len(cp2d)//n)]
    return {'tsr': case['tsr'], 'radius': radius, 'speed_m_s': case['speed_m_s'],
            'cp2d_last3': float(cp2d[last].mean()), 'cp2d_prev3': float(cp2d[prev].mean()),
            'cp2d_change': float(cp2d[last].mean()-cp2d[prev].mean()), 'cp2d_per_rev': per_rev,
            'torque_consistency': float(q_int[last].mean()/q_rep[last].mean()),
            'mid_panel_heights_m': [float(height(1, k).mean()) for k in mid],
            'cp3d_rotor_last3': float((q_rep[last]*omega/(.5*RHO*case['speed_m_s']**3*2*radius*ASPECT*CHORD)).mean()),
            'cp2d_azimuth_last_rev': [float(x) for x in cp2d[-n:]]}


QB_CASES = [n for n in CASES if n.startswith(('target_tsr', 'control_')) and not n.endswith(('_dphi1', '_fine', '_inner40'))]

POLAR_DIR = Path('output/profile_polars/20261120')


def run_design(name, representation='unwrapped_cdmax2'):
    """QBlade counterpart of an SU2 design-section case (PREREGISTRATION in profile_polars).

    representation: 'unwrapped_cdmax2' / 'unwrapped_cdmax1.5' (XFOIL of the conformally unwrapped
    section, 2-point off) or 'naca0021_pitch12.8' (old stand-in, 2-point on; information only).
    Lengths in horizontal chords of the CAD section, matching the SU2 mesh scaling.
    """
    from aero.su2_rotor2d import cad_section_shapes
    from aero.su2_rotor_campaign import SECTION_SOURCE
    spec = CASES[name]
    _, r_ref, info = cad_section_shapes(SECTION_SOURCE, spec['section'])
    c_h = info['chord_m']
    if representation.startswith('unwrapped'):
        cdm = representation.split('cdmax')[1]
        cov = json.loads((POLAR_DIR/f'station{spec["section"]}_cdmax{cdm}'/'coverage.json').read_text())
        pl = cov['placement']
        chord, arm, twist = pl['chord_m']/c_h, pl['qc_radius_m']/c_h, pl['twist_le_out_deg']
        polar = POLAR_DIR/f'station{spec["section"]}_cdmax{cdm}'/cov['polar_file']
        airfoil, two_point = polar.parent/'foil.afl', False
    else:
        chord, arm, twist, polar, airfoil, two_point = 1., r_ref, 12.8, rq.POLAR, None, True
    speed = RE*NU/CHORD/spec['tsr']          # omega * r_ref * (1 chord) / nu = RE, as in SU2
    stations = [(z, chord, arm, twist, 0., .25) for z in (0., ASPECT*CHORD)]
    folder = OUTPUT/f'{name}__{representation}'
    if (folder/'summary.json').exists():
        return json.loads((folder/'summary.json').read_text())
    case = rq.write_case(folder, spec['tsr'], speed=speed, dynstall='oye', dphi_deg=5., revolutions=REVS,
                         panels=PANELS, stations=stations, blades=3, rho=RHO, nu=NU, radius_ref=r_ref,
                         store_blade=True, polar=polar, airfoil=airfoil, two_point=two_point)
    status = rq.run_case(folder, timeout=7200)
    summary = {'name': name, 'representation': representation, 'status': status,
               'placement': {'chord': chord, 'arm': arm, 'twist_le_out_deg': twist, 'two_point': two_point,
                             'polar': str(polar)},
               **analyse(folder, case, r_ref, arm)}
    (folder/'summary.json').write_text(json.dumps(summary, indent=1)+'\n')
    (folder/'results.txt').unlink(missing_ok=True)
    for sub in ('Polars', 'Airfoils'):
        shutil.rmtree(folder/sub, ignore_errors=True)
    print(json.dumps({k: summary[k] for k in ('name', 'representation', 'cp2d_last3', 'cp2d_change', 'torque_consistency')}), flush=True)
    return summary

if __name__ == '__main__':
    if sys.argv[1:2] == ['design']:
        from aero.su2_rotor_campaign import DESIGN_CASES
        for rep in sys.argv[2:] or ('unwrapped_cdmax2', 'unwrapped_cdmax1.5', 'naca0021_pitch12.8'):
            for name in DESIGN_CASES:
                run_design(name, rep)
    else:
        for name in (sys.argv[1:] or QB_CASES):
            run(name)
