"""Recover where QBlade actually places each blade panel from its kinematic outputs.

The SIL library cannot export blade geometry, but two per-panel outputs depend
only on geometry and the prescribed motion, not on induction or polars:
  * |Relative Velocity from Blade Movement| = omega * r_eval  -> panel radius
  * |Total Velocity (w/o Induction)|^2 = U^2 + (omega r)^2 + 2 U omega r sin(theta + phase)
    -> its first azimuthal harmonic gives the panel's azimuthal placement.
Both are read over full revolutions of a short run.
"""
import math
from pathlib import Path

import numpy as np


def lead_deg(x, z):
    """Azimuth in the approved travel direction: CAD motion (r_z, -r_x) is d/dphi of phi = atan2(x, z)."""
    return math.degrees(math.atan2(x, z))


def cad_sections(source):
    """Per station: height, chord, and LE/QC/TE radius and travel-direction lead angle (unwrapped)."""
    import json
    data = json.loads(Path(source).read_text())
    rows, prev = [], None
    for st in data['stations']:
        le, te = st['leading_edge_m'], st['trailing_edge_m']
        row = {'height_m': st['height_m'], 'chord_m': st['shape']['chord_m']}
        for name, f in (('le', 0.), ('qc', .25), ('te', 1.)):
            x, z = le[0]+f*(te[0]-le[0]), le[2]+f*(te[2]-le[2])
            phi = lead_deg(x, z)
            if prev is not None:
                phi += 360.*round((prev[name]-phi)/360.)
            row[f'{name}_radius_m'], row[f'{name}_lead_deg'] = math.hypot(x, z), phi
        row['qc_export_error_m'] = math.dist((le[0]+.25*(te[0]-le[0]), le[2]+.25*(te[2]-le[2])),
                                             (st['quarter_chord_m'][0], st['quarter_chord_m'][2]))
        row['horizontal_chord_m'] = math.dist((le[0], le[2]), (te[0], te[2]))
        prev = {n: row[f'{n}_lead_deg'] for n in ('le', 'qc', 'te')}
        rows.append(row)
    return rows, data


def qblade_stations(rows, anchor):
    """QBlade (height, chord, radius, twist, circ, p_axis) anchored at 'le', 'qc' or 'te'.

    Twist is the LE-outward angle of the chord from the travel tangent at the anchor point,
    i.e. assumes QBlade measures twist about the local tangent at the pitch axis.
    circ is the anchor's lead angle relative to the bottom anchor (QBlade +circ = lead).
    """
    f = {'le': 0., 'qc': .25, 'te': 1.}[anchor]
    out = []
    for row in rows:
        r, phi = row[f'{anchor}_radius_m'], math.radians(row[f'{anchor}_lead_deg'])
        # Unit radial and travel tangent at the anchor in a frame where phi is measured in travel direction.
        le = (row['le_radius_m']*math.sin(math.radians(row['le_lead_deg'])), row['le_radius_m']*math.cos(math.radians(row['le_lead_deg'])))
        te = (row['te_radius_m']*math.sin(math.radians(row['te_lead_deg'])), row['te_radius_m']*math.cos(math.radians(row['te_lead_deg'])))
        fwd = (le[0]-te[0], le[1]-te[1])  # TE -> LE, should point along travel
        radial, tangent = (math.sin(phi), math.cos(phi)), (math.cos(phi), -math.sin(phi))
        twist = math.degrees(math.atan2(fwd[0]*radial[0]+fwd[1]*radial[1], fwd[0]*tangent[0]+fwd[1]*tangent[1]))
        out.append((row['height_m'], row['horizontal_chord_m'], r, twist,
                    row[f'{anchor}_lead_deg']-rows[0][f'{anchor}_lead_deg'], f))
    return out


def expected_qc(rows, height, anchor):
    """CAD quarter-chord (radius, lead relative to bottom anchor) at a height, linear in (r, lead)."""
    hs = [r['height_m'] for r in rows]
    i = max(0, min(len(rows)-2, int(np.searchsorted(hs, height))-1))
    t = (height-hs[i])/(hs[i+1]-hs[i])
    r = rows[i]['qc_radius_m']*(1-t)+rows[i+1]['qc_radius_m']*t
    lead = rows[i]['qc_lead_deg']*(1-t)+rows[i+1]['qc_lead_deg']*t
    return r, lead-rows[0][f'{anchor}_lead_deg']


def geometry_check(source, output, tsr=2., wind=6., dphi=2., revolutions=2, panels=20):
    import json, shutil
    from aero import rvat_qblade as rq
    rows, data = cad_sections(source)
    r_ref = data['reference_geometry']['radius_m']
    runs = {}
    for anchor in ('qc', 'le', 'te'):
        folder = Path(output)/f'anchor_{anchor}'
        st = qblade_stations(rows, anchor)
        case = rq.write_case(folder, tsr, speed=wind, dynstall='none', dphi_deg=dphi, revolutions=revolutions,
                             panels=panels, stations=st, blades=data['blade_count'], rho=1.225, nu=1.5e-5,
                             radius_ref=r_ref, store_blade=True)
        status = rq.run_case(folder)
        omega = tsr*wind/r_ref
        panels_out = panel_kinematics(folder/'results.txt', omega, case['steps_per_rev'])
        for p in panels_out:
            er, el = expected_qc(rows, p['height_m'], anchor)
            # Angle difference wrapped to (-180, 180]: atan2 phase is periodic, CAD lead is unwrapped.
            dlead = (p['phase_deg']-90.-el+180.) % 360.-180.
            p.update({'lead_deg': p['phase_deg']-90., 'cad_radius_m': er, 'cad_lead_deg': el,
                      'radius_error_mm': 1e3*(p['radius_m']-er), 'lead_error_deg': dlead})
        (folder/'results.txt').unlink(missing_ok=True)
        for sub in ('Polars', 'Airfoils'):
            shutil.rmtree(folder/sub, ignore_errors=True)
        runs[anchor] = {'returncode': status['returncode'], 'panels': panels_out,
                        'max_abs_radius_error_mm': max(abs(p['radius_error_mm']) for p in panels_out),
                        'max_abs_lead_error_deg': max(abs(p['lead_error_deg']) for p in panels_out),
                        'twist_input_deg': [s[3] for s in st]}
    gates = {f'{a}_{g}': ok for a, run in runs.items() for g, ok in
             (('g1_radius_le_1mm', run['max_abs_radius_error_mm'] <= 1.),
              ('g2_lead_le_0p5deg', run['max_abs_lead_error_deg'] <= .5))}
    gates['all_pass'] = all(gates.values())
    result = {'study': 'qblade_helical_geometry_check_v1', 'preregistration': 'PREREGISTRATION.md',
              'source': str(source), 'runs': runs, 'gates': gates}
    (Path(output)/'results.json').write_text(json.dumps(result, indent=1)+'\n')
    return result


def read_results(path):
    lines = Path(path).read_text().splitlines()
    header = lines[2].split()
    data = np.array([[float(x) for x in l.split()] for l in lines[3:] if l.strip()])
    return header, data


def panel_kinematics(results_path, omega, steps_per_rev, revolutions=1, blade=1):
    """Per panel: height, evaluation radius, first-harmonic azimuth phase (deg) of |W_noind|^2."""
    header, data = read_results(results_path)
    data = data[-steps_per_rev*revolutions:]
    col = {h: i for i, h in enumerate(header)}
    azi = np.radians(data[:, col[f'Azimuthal~Angle~BLD_{blade}~[deg]']])
    panels = []
    k = 0
    while f'Height~BLD_{blade}~PAN_{k}~[m]' in col:
        h = data[:, col[f'Height~BLD_{blade}~PAN_{k}~[m]']]
        vm = data[:, col[f'Relative~Velocity~from~Blade~Movement~BLD_{blade}~PAN_{k}~[m/s]']]
        w = data[:, col[f'Total~Velocity~(w/o~Induction)~BLD_{blade}~PAN_{k}~[m/s]']]
        w2 = w**2 - np.mean(w**2)
        a, b = 2*np.mean(w2*np.cos(azi)), 2*np.mean(w2*np.sin(azi))
        panels.append({'panel': k, 'height_m': float(np.mean(h)), 'height_std_m': float(np.std(h)),
                       'radius_m': float(np.mean(vm))/omega, 'radius_std_m': float(np.std(vm))/omega,
                       'harmonic_amplitude': float(math.hypot(a, b)),
                       'phase_deg': float(math.degrees(math.atan2(a, b)))})
        k += 1
    return panels
