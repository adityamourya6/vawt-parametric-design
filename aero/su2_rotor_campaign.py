"""SU2 2D URANS reference cases for the lifting-line adequacy check at high chord/radius.

Preregistration: output/su2_rotor2d/20261120/PREREGISTRATION.md
Usage: python -m aero.su2_rotor_campaign probe <case> <steps>
       python -m aero.su2_rotor_campaign run [workers]
       python -m aero.su2_rotor_campaign evaluate
"""
import json
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from aero import su2_rotor2d as s2

OUTPUT = Path('output/su2_rotor2d/20261120')
RE = 3.6e5
REVS = 10
TARGET = {'c_over_r': .8, 'pitch_deg': 12.8}   # helical mid-height section: c/R ~0.8, QC pitch LE-out ~12.8 deg
CONTROL = {'c_over_r': .28, 'pitch_deg': 0.}   # UNH-RVAT-like straight rotor where QBlade matched measurements
MESHES = {'base': {'rotor_size': .12, 'surface_n': 160}, 'fine': {'rotor_size': .08, 'surface_n': 240}}

CASES = {}
for t in (1.0, 1.5, 2.0):
    CASES[f'target_tsr{t:.1f}'] = {**TARGET, 'tsr': t, 'dphi': 2., 'mesh': 'base'}
for t in (1.5, 2.0):
    CASES[f'control_tsr{t:.1f}'] = {**CONTROL, 'tsr': t, 'dphi': 2., 'mesh': 'base'}
CASES['target_tsr1.5_dphi1'] = {**TARGET, 'tsr': 1.5, 'dphi': 1., 'mesh': 'base'}
CASES['target_tsr1.5_fine'] = {**TARGET, 'tsr': 1.5, 'dphi': 2., 'mesh': 'fine'}
# Amendment A (PREREGISTRATION_A.md): actual wrapped CAD mid-height section, placed as exported.
SECTION_SOURCE = Path('output/aero_foundation/20261109/accepted_sections/doe1105base.json')
DESIGN_CASES = {f'design_s8_tsr{t:.1f}': {'section': 8, 'tsr': t, 'dphi': 2., 'mesh': 'base'} for t in (1.0, 1.5, 2.0)}
CASES.update(DESIGN_CASES)


def mesh_folder(spec):
    if 'section' in spec:
        return OUTPUT/'meshes'/f"doe1105base_s{spec['section']}_{spec['mesh']}"
    return OUTPUT/'meshes'/f"cR{spec['c_over_r']:.2f}_p{spec['pitch_deg']:g}_{spec['mesh']}"


def ensure_mesh(spec):
    folder = mesh_folder(spec)
    if not (folder/'mesh.su2').exists():
        if 'section' in spec:
            fn, r, info = s2.cad_section_shapes(SECTION_SOURCE, spec['section'])
            rep = s2.build_mesh(folder, r, None, shape_fn=fn, **MESHES[spec['mesh']])
            rep.update({'cad_section': info, 'pitch_le_out_deg': None})
            (folder/'mesh_report.json').write_text(json.dumps(rep, indent=1)+'\n')
        else:
            s2.build_mesh(folder, 1/spec['c_over_r'], spec['pitch_deg'], **MESHES[spec['mesh']])
    return folder


def case_radius(spec):
    if 'section' in spec:
        return s2.cad_section_shapes(SECTION_SOURCE, spec['section'])[1]
    return 1/spec['c_over_r']


def prepare(name, revolutions=REVS, folder=None):
    spec = CASES[name]
    mesh = ensure_mesh(spec)
    folder = Path(folder or OUTPUT/'cases'/name)
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copy(mesh/'mesh.su2', folder/'mesh.su2')
    case = s2.write_config(folder, case_radius(spec), spec['tsr'], RE, dphi_deg=spec['dphi'],
                           revolutions=revolutions, inner_iter=20, cfl=100.)
    case.update({'name': name, 'spec': spec, 'mesh_report': json.loads((mesh/'mesh_report.json').read_text())})
    (folder/'case.json').write_text(json.dumps(case, indent=1)+'\n')
    return folder


def run_one(name, threads=8):
    folder = OUTPUT/'cases'/name
    if (folder/'done.json').exists():
        return json.loads((folder/'done.json').read_text())
    prepare(name)
    status = s2.run(folder, threads=threads)
    for f in folder.glob('restart_flow*.dat'):
        f.unlink()
    (folder/'mesh.su2').unlink(missing_ok=True)
    (folder/'done.json').write_text(json.dumps(status, indent=1)+'\n')
    print({'case': name, **status}, flush=True)
    return status


def campaign(workers=2, names=None):
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(run_one, names or CASES))


def cfd_cp(name):
    folder = OUTPUT/'cases'/name
    if not (folder/'history.csv').exists():
        return None
    out = s2.power_coefficient(folder, revolutions=3)
    out['complete'] = out['revolutions_done'] >= REVS
    return out


def evaluate():
    qb_dir = OUTPUT/'qblade'
    qb = {n: json.loads((qb_dir/n/'summary.json').read_text()) for n in CASES if (qb_dir/n/'summary.json').exists()}
    cfd = {n: cfd_cp(n) for n in CASES}
    rows = {}
    for n in CASES:
        c, q = cfd[n], qb.get(n)
        rows[n] = {**CASES[n], 'cfd_cp': c and c['cp_last'], 'cfd_change': c and c['cp_prev'] is not None and c['cp_last']-c['cp_prev'],
                   'cfd_complete': bool(c and c['complete']), 'qblade_cp': q and q['cp2d_last3'],
                   'qblade_change': q and q['cp2d_change']}
        if rows[n]['cfd_cp'] is not None and rows[n]['qblade_cp'] is not None:
            rows[n]['D'] = rows[n]['qblade_cp']-rows[n]['cfd_cp']
    target = [n for n in CASES if n.startswith('target_tsr') and CASES[n]['dphi'] == 2. and CASES[n]['mesh'] == 'base']
    control = [n for n in CASES if n.startswith('control_')]
    gates = {}
    complete = all(rows[n]['cfd_complete'] for n in CASES) and all(n in qb for n in target+control)
    gates['all_runs_complete'] = complete
    if complete:
        base = rows['target_tsr1.5']['cfd_cp']
        gates['N1_cfd_periodic'] = all(abs(rows[n]['cfd_change']) <= .01 for n in CASES)
        gates['N2_dphi1'] = abs(rows['target_tsr1.5_dphi1']['cfd_cp']-base) <= .02
        gates['N2_fine_mesh'] = abs(rows['target_tsr1.5_fine']['cfd_cp']-base) <= .02
        gates['N3_qblade_periodic'] = all(abs(rows[n]['qblade_change']) <= .01 for n in target+control)
        gates['numerics_pass'] = all(gates[k] for k in ('N1_cfd_periodic', 'N2_dphi1', 'N2_fine_mesh', 'N3_qblade_periodic'))
        d_ctrl = max(abs(rows[n]['D']) for n in control)
        tol = max(.05, 1.5*d_ctrl)
        gates['A1_tolerance'] = tol
        gates['A1_target_within_tolerance'] = all(abs(rows[n]['D']) <= tol for n in target)
        best = lambda key: max(target, key=lambda n: rows[n][key])
        gates['A2_same_best_tsr'] = best('cfd_cp') == best('qblade_cp')
        gates['best_tsr'] = {'cfd': CASES[best('cfd_cp')]['tsr'], 'qblade': CASES[best('qblade_cp')]['tsr']}
        gates['qblade_usable_at_cR0p8'] = gates['A1_target_within_tolerance'] and gates['A2_same_best_tsr']
    result = {'study': 'su2_vs_qblade_2d_v1', 'preregistration': 'PREREGISTRATION.md', 'reynolds_omegaRc': RE,
              'cases': rows, 'gates': gates}
    (OUTPUT/'results.json').write_text(json.dumps(result, indent=1)+'\n')
    return result


def plot(result):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.8), sharey=False)
    for ax, group, title in ((axes[0], 'control_', 'Control: c/R = 0.28, pitch 0'),
                             (axes[1], 'target_tsr', 'Target: c/R = 0.8, pitch 12.8 deg LE-out')):
        names = [n for n in result['cases'] if n.startswith(group) and not n.endswith(('_dphi1', '_fine'))]
        tsr = [result['cases'][n]['tsr'] for n in names]
        for key, color, label in (('cfd_cp', 'k', 'SU2 2D URANS (SA, fully turbulent)'), ('qblade_cp', 'C0', 'QBlade LLFVW + OYE, mid-span')):
            vals = [result['cases'][n][key] for n in names]
            ax.plot(tsr, vals, '-o', color=color, ms=4, label=label)
        for n, m in (('target_tsr1.5_dphi1', 's'), ('target_tsr1.5_fine', '^')):
            if group == 'target_tsr' and result['cases'][n]['cfd_cp'] is not None:
                ax.plot([1.5], [result['cases'][n]['cfd_cp']], m, color='k', mfc='none', label=n.split('_')[-1]+' (SU2 check)')
        ax.axhline(0, color='k', lw=.5); ax.grid(alpha=.3); ax.set_title(title, fontsize=9); ax.set_xlabel('TSR')
    axes[0].set_ylabel('2D Cp per unit span'); axes[1].legend(fontsize=7)
    fig.suptitle('Same NACA 0021 3-blade 2D rotor, Re = 3.6e5: QBlade lifting line vs SU2', fontsize=9)
    fig.tight_layout(); fig.savefig(OUTPUT/'comparison.png', dpi=140); plt.close(fig)


if __name__ == '__main__' and sys.argv[1] == 'evaluate':
    plot(evaluate())
elif __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'probe':
        name, steps = sys.argv[2], int(sys.argv[3])
        spec = CASES[name]
        folder = prepare(name, revolutions=steps*spec['dphi']/360, folder=OUTPUT.parent/'probe'/name)
        status = s2.run(folder, threads=8)
        rows = (folder/'history.csv').read_text().splitlines()
        print(status, 'cells', json.loads((folder/'case.json').read_text())['mesh_report']['cells'],
              'rows', len(rows)-1, 'last rms[Rho]', rows[-1].split(',')[4].strip())
        shutil.rmtree(folder)
    elif cmd == 'run':
        campaign(int(sys.argv[2]) if len(sys.argv) > 2 else 2)
    elif cmd == 'run_design':
        campaign(2, list(DESIGN_CASES))
    elif cmd == 'mesh_design':
        print(json.loads((ensure_mesh(DESIGN_CASES['design_s8_tsr1.5'])/'mesh_report.json').read_text()))
