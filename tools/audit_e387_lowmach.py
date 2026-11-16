"""Archive pinned source evidence before a low-Mach conditioning trial."""
import hashlib
import json
from pathlib import Path
import urllib.request
from aero.su2_backend import binary_hash
from aero.su2_continuation_report import options

SOURCE = Path('output/e387_acceleration_continuation/20261116/block01/run')
FILES = {
    'config_template.cfg': [(1884, 1896)],
    'Common/src/CConfig.cpp': [(2050, 2059)],
    'SU2_CFD/src/solvers/CEulerSolver.cpp': [(2517, 2538), (2704, 2770)],
    'SU2_CFD/include/solvers/CFVMFlowSolverBase.hpp': [(957, 1024)],
}


def audit(destination):
    root = Path(destination); root.mkdir(parents=True, exist_ok=False)
    sources = []
    for path, ranges in FILES.items():
        url = 'https://raw.githubusercontent.com/su2code/SU2/v8.6.0/'+path
        data = urllib.request.urlopen(url, timeout=60).read(); lines = data.decode().splitlines()
        sources.append({'url': url, 'sha256': hashlib.sha256(data).hexdigest(),
                        'excerpts': [{'first_line': a, 'last_line': b, 'text': '\n'.join(lines[a-1:b])} for a,b in ranges]})
    cfg = options(SOURCE/'case.cfg')
    assert cfg['CONV_NUM_METHOD_FLOW'] == 'ROE' and cfg['TIME_DISCRE_FLOW'] == 'EULER_IMPLICIT'
    assert cfg['MACH_NUMBER'] == '0.06' and 'LOW_MACH_PREC' not in cfg
    report = {'sources': sources, 'case': str(SOURCE/'case.cfg'), 'case_sha256': binary_hash(SOURCE/'case.cfg'),
              'checkpoint_sha256': binary_hash(SOURCE/'restart_flow.dat'),
              'observed_options': {k: cfg[k] for k in ['MACH_NUMBER', 'CONV_NUM_METHOD_FLOW', 'TIME_DISCRE_FLOW', 'CFL_NUMBER', 'KIND_TURB_MODEL', 'KIND_TRANS_MODEL', 'RESTART_SOL']},
              'source_defaults': {'LOW_MACH_PREC': False, 'LOW_MACH_CORR': False, 'MIN_ROE_TURKEL_PREC': .01, 'MAX_ROE_TURKEL_PREC': .2},
              'shown_parameter_formula': 'min(1, max(max(M_local^2,1e-10), MAX_ROE_TURKEL_PREC*M_infinity^2))',
              'hypothesis': 'With Mach0.06 and persistent force/transition evolution, test whether enabling the shown implicit pseudo-time preconditioner improves finite-interval numerical behavior at a matched start.',
              'trial': {'source_completed_updates': 702, 'updates_each': 100, 'control': 'LOW_MACH_PREC=NO', 'candidate': 'LOW_MACH_PREC=YES', 'fixed_cfl': 2., 'threads': 1, 'linear_cap': 20,
                        'policy': 'Keep original convergence policy. This100-update comparison cannot qualify a steady point; inspect full histories, inner targets, finite/sign checkpoint and wall changes.'},
              'interpretation': 'The inspected implicit path substitutes a block pseudo-time diagonal for the scalar V/dt diagonal; its displayed RHS remains minus the algebraic residual. No convective flux option is changed by the proposed trial. This is not a proof that finite-iteration results or converged roots agree.',
              'limits': 'Tagged upstream source evidence is not an independent audit of the executable build or an exhaustive search of every call path. No cause, physical unsteadiness, startup duration or aerodynamic accuracy established.',
              'aerodynamic_validated': False, 'actual_design_eligible': False}
    (root/'audit.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({k: report[k] for k in ['observed_options', 'source_defaults', 'trial']}, indent=2))


if __name__ == '__main__':
    import sys
    audit(sys.argv[1])
