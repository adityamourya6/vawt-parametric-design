"""Read-only, file-aware initialization/lineage audit of the pinned E387 route."""
import hashlib
import json
from pathlib import Path
import urllib.request

from aero.su2_backend import binary_hash, read_history
from aero.su2_continuation_report import options

REFERENCE = Path('output/su2_low_re/20261111')
CURRENT = Path('output/e387_acoustic_cfl_long/20261118/matched301')
CACHE = Path.home()/'AppData/Local/Temp/vawt_su2_860_audit'
BASE = 'https://raw.githubusercontent.com/su2code/SU2/v8.6.0/'
SOURCES = {
    'SU2_CFD/src/solvers/CEulerSolver.cpp': [(292, 299)],
    'SU2_CFD/src/solvers/CTurbSSTSolver.cpp': [(113, 128), (146, 152)],
    'SU2_CFD/src/solvers/CTransLMSolver.cpp': [(110, 134)],
    'Common/src/CConfig.cpp': [(1564, 1567), (2052, 2054), (2067, 2069)],
}


def initial_scalars(tu_fraction, velocity=0.06, rho=1., mu=3e-7, viscosity_ratio=1.):
    """Tagged SST/LM formulas at the low-intensity settings used here.

    Inputs rho/mu/velocity are explicit nondimensional assumptions, not a
    recovery of runtime dimensional values from a configuration file.
    """
    if not (0.00027 <= tu_fraction <= 0.013):
        raise ValueError('Only audited 0.027%-1.3% LM correlation branch supported')
    if min(velocity, rho, mu, viscosity_ratio) <= 0:
        raise ValueError('Positive reference quantities required')
    intensity = 100*tu_fraction
    k = 1.5*velocity**2*tu_fraction**2
    return {'k_inf': k, 'omega_inf': rho*k/(mu*viscosity_ratio),
            'gamma_inf': 1.,
            're_theta_inf': 1173.51-589.428*intensity+0.2196/intensity**2}


def trace_state(path, seen=None):
    """Trace exact state files: restart_input is an alias, never an endpoint.

    Metadata offsets are checked against the recursively verified native-file
    chain. This counts numerical updates, not one continuous solver history.
    """
    path = Path(path)
    seen = set() if seen is None else set(seen)
    identity = str(path.resolve())
    if identity in seen:
        raise ValueError('Cyclic restart lineage')
    seen.add(identity)
    folder = path.parent
    run = json.loads((folder/'run.json').read_text())
    cfg = options(folder/'case.cfg')
    restart = run.get('restart')
    links = []
    misses = None
    if restart:
        source = Path(restart['source'])
        copied = folder/restart['copied_input']
        sha = restart['sha256']
        if binary_hash(source) != sha or binary_hash(copied) != sha:
            raise ValueError('Restart source/copy identity mismatch')
        parent, links = trace_state(source, seen)
        if parent != run['iteration_offset'] or parent != restart['iteration_offset']:
            raise ValueError('Declared offset disagrees with exact input lineage')
    else:
        parent = 0
        if run['iteration_offset'] != 0 or cfg.get('RESTART_SOL') != 'NO':
            raise ValueError('Fresh-start metadata/configuration mismatch')
    if path.name == 'restart_input.dat':
        if not restart:
            raise ValueError('Input alias without restart provenance')
        count = parent
        kind = 'input_alias_no_updates'
    elif path.name == 'restart_flow.dat':
        if run['status'] != 'batch_completed':
            raise ValueError('Cannot count incomplete endpoint as final native state')
        rows = read_history(folder/'history.csv')
        if len(rows) != run['history_rows'] or [v['Inner_Iter'] for v in rows] != list(range(len(rows))):
            raise ValueError('Nonconsecutive or mismatched endpoint history')
        if binary_hash(path) != binary_hash(folder/'restart_flow.dat'):
            raise ValueError('Endpoint identity mismatch')
        count = parent+len(rows)
        kind = 'completed_endpoint'
        keys = ['LinSolRes', 'LinSolResTurb', 'LinSolResTrans']
        if all(all(k in v for k in keys) for v in rows):
            misses = {k: sum(v[k] > -6 for v in rows) for k in keys}
    else:
        raise ValueError('Only base endpoints and explicit input aliases supported')
    return count, links+[{'file': str(path), 'sha256': binary_hash(path), 'kind': kind,
                         'completed_lineage_updates': count, 'batch_status': run['status'],
                         'run_metadata_sha256': binary_hash(folder/'run.json'),
                         'case_sha256': binary_hash(folder/'case.cfg'),
                         'counted_endpoint_linear_target_misses': misses,
                         'restart_sol': cfg.get('RESTART_SOL'),
                         'cfl': cfg.get('CFL_NUMBER'), 'low_mach_prec': cfg.get('LOW_MACH_PREC', '<default>'),
                         'linear_cap': cfg.get('LINEAR_SOLVER_ITER')}]


def audit(destination):
    out = Path(destination)
    out.mkdir(parents=True, exist_ok=False)
    manifest = json.loads((REFERENCE/'summary.json').read_text())
    sources = []
    for name, item in {**manifest['reference_input_sources'], 'tutorials.py': manifest['harness_source']}.items():
        # The large reference mesh already has pinned local provenance; do not
        # download a second copy just to audit initialization.
        local = REFERENCE/name
        if binary_hash(local) != item['sha256']:
            raise ValueError('Pinned reference input changed: '+name)
        if name != 'ogrid_e387.su2':
            raw = urllib.request.urlopen(item['url'], timeout=30).read()
            if hashlib.sha256(raw).hexdigest() != item['sha256']:
                raise ValueError('Tagged reference differs from pinned archive')
        sources.append({'file': str(local), **item})
    code = []
    for relative, ranges in SOURCES.items():
        url = BASE+relative
        raw = urllib.request.urlopen(url, timeout=30).read()
        cached = CACHE/Path(relative).name
        if raw != cached.read_bytes():
            raise ValueError('Tagged source differs from previously cached source')
        lines = raw.decode().splitlines()
        code.append({'url': url, 'sha256': hashlib.sha256(raw).hexdigest(),
                     'excerpts': [{'first_line': a, 'last_line': b, 'text': '\n'.join(lines[a-1:b])} for a,b in ranges]})
    template = options(REFERENCE/'transitional_SST_LM_model_ConfigFile.cfg')
    current = options(CURRENT/'cfl20/case.cfg')
    differences = {k: {'tutorial': template.get(k), 'current': current.get(k)}
                   for k in sorted(template.keys() | current.keys()) if template.get(k) != current.get(k)}
    harness = (REFERENCE/'tutorials.py').read_text().splitlines()
    harness_excerpt = '\n'.join(harness[275:283])
    if 'test_iter  = 20' not in harness_excerpt or 'no_restart = True' not in harness_excerpt:
        raise ValueError('Pinned E387 SST harness changed')
    lineages = {}
    for label in ['cfl2', 'cfl20']:
        count, chain = trace_state(CURRENT/label/'restart_flow.dat')
        if count != 2034:
            raise ValueError('Unexpected current endpoint lineage')
        lineages[label] = {'completed_lineage_updates': count, 'chain': chain}
    data = {'reference_sources': sources, 'tagged_source': code,
            'reference_harness_excerpt': harness_excerpt, 'explicit_option_differences': differences,
            'reference_mesh_sha256': manifest['reference_input_sources']['ogrid_e387.su2']['sha256'],
            'current_mesh_sha256': json.loads((CURRENT/'experiment.json').read_text())['mesh_sha256'],
            'initial_scalar_examples': {
                'tutorial_tu_0p1percent_ratio10': initial_scalars(.001, viscosity_ratio=10),
                'current_tu_0p06percent_ratio1': initial_scalars(.0006)},
            'scalar_example_assumptions': {'velocity': .06, 'rho': 1., 'mu': 3e-7,
                                         'scope': 'Explicit ideal-gas/Mach normalization example; not measured startup or runtime fields'},
            'lineages': lineages, 'additional_cfd_updates': 0,
            'required_preliminary_solve_found_in_supplied_reference': False,
            'root_cause_established': False, 'convergence_demonstrated': False,
            'qualified_coefficients': None, 'actual_design_eligible': False}
    (out/'audit.json').write_text(json.dumps(data, indent=2)+'\n')
    print(json.dumps({'branches_verified': list(lineages), 'lineage_updates': 2034,
                      'reference_inputs_verified': len(sources), 'tagged_sources_verified': len(code),
                      'additional_cfd_updates': 0}, indent=2))
    return data


if __name__ == '__main__':
    import sys
    audit(sys.argv[1])
