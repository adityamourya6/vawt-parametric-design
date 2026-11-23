"""ESTIMATE of support-arm drag loss for blades-only CFD/QBlade results (no meshing).

Each rotor has 2 arm levels x N blades = 2N elliptical arms (section 30 mm along the direction of motion,
8 mm thick across it: MATHEMATICAL_MODEL.md section 7, A_e = 15 mm, B_e = 4 mm), running from the hub (OD 45 mm,
r_in = 22.5 mm) out to the blade. Rotation-only drag:
    P_loss = n_arms * 0.5 rho Cd t omega^3 (r_out^4 - r_in^4) / 4,   Delta Cp = P_loss / (0.5 rho U^3 * 2 R H)
- The wind adds to the relative speed over part of each revolution; it is ignored here (TSR > 1, speed ~ omega r).
- Cd is unknown for this section at Re ~ 1e4: a range 0.3 to 1.0 (frontal-thickness basis) is assumed. ESTIMATE.
- r_out is bracketed by the guide radius (trailing edge line) and the blade outer radius.
- The shaft and hubs are not included.
Usage: python tools/strut_loss_estimate.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'output/rotor_validation/20261123/fluent_three/strut_loss_estimate.json'
RHO, U, H, T_ARM, R_IN = 1.225, 6., .41, .008, .0225
CDS = (.3, 1.)
TSRS = (1.25, 1.5)


def designs():
    sec = ROOT/'output/rotor_validation/20261123/fluent_three/sections'
    base = json.loads((ROOT/'output/aero_foundation/20261109/accepted_sections/doe1105base.json').read_text())
    out = {'baseline': base}
    for n in ('bo1004', 'bo1019', 's62'):
        out[n] = json.loads((sec/f'{n}.json').read_text())
    return out


def main():
    rep = {'label': 'ESTIMATE: rotation-only arm drag, Cd range assumed; not measured; shaft/hubs excluded',
           'inputs': {'rho': RHO, 'U': U, 'H': H, 'arm_thickness_m': T_ARM, 'r_in_m': R_IN, 'cd_range': CDS}, 'designs': {}}
    for name, g in designs().items():
        N = int(g['blade_count'])
        R_ref = g['reference_geometry']['radius_m']
        R_guide = g['design']['parameters']['guide_radius_mm']/1000
        ref = .5*RHO*U**3*2*R_ref*H
        pts = {}
        for tsr in TSRS:
            w = tsr*U/R_ref
            lo = 2*N*.5*RHO*CDS[0]*T_ARM*w**3*(R_guide**4-R_IN**4)/4/ref
            hi = 2*N*.5*RHO*CDS[1]*T_ARM*w**3*(R_ref**4-R_IN**4)/4/ref
            pts[str(tsr)] = {'delta_cp_low': lo, 'delta_cp_high': hi}
        rep['designs'][name] = {'blades': N, 'arms': 2*N, 'R_ref_m': R_ref, 'R_guide_m': R_guide, 'delta_cp': pts}
        print(name, N, {t: (round(v['delta_cp_low'], 4), round(v['delta_cp_high'], 4)) for t, v in pts.items()})
    OUT.write_text(json.dumps(rep, indent=1)+'\n')


if __name__ == '__main__':
    main()
