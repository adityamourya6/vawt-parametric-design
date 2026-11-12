"""Reproduce the isolated native TSR=2 cell comparison; no power acceptance."""
import hashlib
import json
from pathlib import Path
import numpy as np
from aero.qblade_reference import QBladePolar, read_graph
from aero.momentum import actuator_state, CLASSICAL_BUHL_MODEL
from aero.dms import StraightRotor, straight_dms

ROOT = Path('output/qblade_cell_match/20261111')
REFERENCE = Path('output/qblade_reference/20261111')


def compare():
    induction = read_graph(ROOT/'tsr2_induction.txt')['curves'][0]
    alpha_cl = read_graph(ROOT/'tsr2_alpha_cl.txt')['curves'][0]
    speed_cd = read_graph(ROOT/'tsr2_speed_cd.txt')['curves'][0]
    np.testing.assert_array_equal(induction, read_graph(REFERENCE/'induction.txt')['curves'][0])
    theta = np.radians(induction[:, 0]); a = induction[:, 1]
    v = 3.1*(1-a)
    alpha = np.arctan2(v*np.sin(theta), 6.2+v*np.cos(theta))
    speed = np.hypot(v*np.sin(theta), 6.2+v*np.cos(theta))
    polar = QBladePolar(REFERENCE/'vendor_export/Polars/NACA_0021_MultiRePolar.plr')
    values = [polar.lookup(float(x), float(w*.02163/1.9964e-7)) for x,w in zip(np.degrees(alpha),speed)]
    cl = np.array([p['cl'] for p in values]); cd = np.array([p['cd'] for p in values])
    fx = .5*1.225*.02163*speed**2*(cd*np.cos(theta-alpha)+cl*np.sin(theta-alpha))
    arc_ct = 3*fx/(np.pi*1.225*.04830*3.1**2)
    upstream = theta < np.pi
    interior = upstream & (a > .011)
    closure = np.array([actuator_state(float(x), CLASSICAL_BUHL_MODEL)['thrust_coefficient'] for x in a])
    replay = straight_dms(StraightRotor(.04830,.16258,.02163,3), polar,3.1,2,
        mu=1.225*1.9964e-7, streamtubes=36, closure_model=CLASSICAL_BUHL_MODEL, loading_area_policy='arc')
    result = {'selected_tsr':2, 'prior_curve_index':0,
        'max_alpha_error_deg':float(max(abs(np.degrees(alpha)-alpha_cl[:,0]))),
        'max_relative_speed_error_m_s':float(max(abs(speed-speed_cd[:,0]))),
        'max_cl_error':float(max(abs(cl-alpha_cl[:,1]))),
        'max_cd_error':float(max(abs(cd-speed_cd[:,1]))),
        'interior_upstream_samples':int(sum(interior)),
        'max_interior_arc_buhl_residual':float(max(abs(arc_ct[interior]-closure[interior]))),
        'boundary_arc_buhl_residuals':(arc_ct[upstream & ~interior]-closure[upstream & ~interior]).tolist(),
        'nonpositive_classical_upstream_wakes':int(sum(upstream & (a>=.5))),
        'benchmark_validation_passed':False,
        'raw_export_sha256_lf':{p.name:hashlib.sha256(p.read_text().encode()).hexdigest() for p in ROOT.glob('tsr2_*.txt')},
        'saved_reference_project_sha256':hashlib.sha256((REFERENCE/'matched_reference.qpr').read_bytes()).hexdigest()}
    return result,replay


if __name__ == '__main__':
    result,replay = compare()
    (ROOT/'comparison.json').write_text(json.dumps(result,indent=2)+'\n')
    (ROOT/'reference_option_replay.json').write_text(json.dumps(replay,indent=2)+'\n')
    print(json.dumps(result,indent=2))
    print('Reference replay:', replay['status'], replay.get('reason'))
