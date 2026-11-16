"""One-update solver import probe gated on the separate mesh pilot checks."""
import gzip
import json
from pathlib import Path
import re
from aero.su2_backend import binary_hash, run
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE, EXPECTED_BINARY

ROOT = Path('output/e387_boundary_mesh/20261115')
TEMPLATE = Path('output/su2_low_re/20261111/transitional_SST_LM_model_ConfigFile.cfg')


def campaign(pilot='pilot16'):
    mesh_root = ROOT/pilot
    inspection = json.loads((mesh_root/'inspection.json').read_text())
    if not inspection['development_targets_passed']:
        raise ValueError('Mesh development checks fail; do not run this import probe')
    if binary_hash(EXECUTABLE) != EXPECTED_BINARY:
        raise ValueError('Pinned SU2 executable differs')
    mesh = mesh_root/'mesh.su2'
    manifest = json.loads((mesh_root/'archive.json').read_text())
    if not mesh.exists():
        mesh.write_bytes(gzip.decompress((mesh_root/'mesh.su2.gz').read_bytes()))
    if binary_hash(mesh) != manifest['mesh_sha256']:
        raise ValueError('Selected mesh identity differs')
    settings = {'MESH_FILENAME': 'mesh.su2', 'AOA': '2.04', 'REF_AREA': '1.0', 'REF_LENGTH': '1.0',
                'REYNOLDS_LENGTH': '1.0', 'FREESTREAM_TURBULENCEINTENSITY': '0.0006',
                'FREESTREAM_TURB2LAMVISCRATIO': '1.0', 'CFL_NUMBER': '1.0', 'CFL_ADAPT': 'NO',
                'LINEAR_SOLVER_ITER': '20', 'NUM_METHOD_GRAD': 'WEIGHTED_LEAST_SQUARES',
                'OUTPUT_FILES': '(SURFACE_PARAVIEW_ASCII)'}
    text = TEMPLATE.read_text()
    for key, value in settings.items():
        pattern = rf'^{key}\s*=.*$'
        if re.search(pattern, text, re.MULTILINE):
            text = re.sub(pattern, f'{key}= {value}', text, flags=re.MULTILINE)
        else:
            text += f'\n{key}= {value}\n'
    config = ROOT/'import_input.cfg'
    if config.exists() or (ROOT/'import_probe').exists():
        raise ValueError('Refusing to overwrite import evidence')
    config.write_text(text)
    spec = {'selected_pilot': pilot, 'mesh_sha256': manifest['mesh_sha256'],
            'template_sha256': binary_hash(TEMPLATE), 'settings_overrides': settings,
            'iterations': 1, 'threads': 1, 'purpose': 'Mesh import, preprocessing and finite history export only',
            'conditions_scope': 'Nominal Re200k/Mach0.06/alpha2.04 startup. Tu0.06% and viscosity ratio1 are explicit hypotheses; incident turbulence/decay and experimental matching remain unqualified.',
            'reference_scope': 'Nominal Table I chord=1, area per unit span=1, moment origin=(.25,0). Dimensional density is solver-scaled; tunnel pressure matching is not claimed.'}
    (ROOT/'import_spec.json').write_text(json.dumps(spec, indent=2)+'\n')
    result = run(EXECUTABLE, config, mesh, ROOT/'import_probe', iterations=1,
                 threads=1, timeout_s=180, history_fields=HISTORY)
    (ROOT/'import_probe/mesh.su2.gz').write_bytes(gzip.compress(mesh.read_bytes(), mtime=0))
    print(json.dumps({k: result[k] for k in ['status', 'history_rows', 'version_banner_verified',
                                           'aerodynamic_validated', 'actual_design_eligible']}, indent=2))
    if result['status'] != 'batch_completed' or result['history_rows'] != 1:
        raise RuntimeError('Import/startup probe failed; inspect retained evidence')


if __name__ == '__main__':
    campaign()
