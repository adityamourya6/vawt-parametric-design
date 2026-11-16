"""Isolated one-update restart-read probe; never overwrite the block endpoint."""
import gzip
import json
from pathlib import Path
import re
import shutil
from aero.su2_backend import binary_hash, run
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE, EXPECTED_BINARY


def verify(root):
    root = Path(root); source = root/'run'
    if binary_hash(EXECUTABLE) != EXPECTED_BINARY:
        raise ValueError('Executable differs')
    assessment = json.loads((root/'assessment.json').read_text())
    spec = json.loads((root/'experiment.json').read_text())
    checkpoint = source/'restart_flow.dat'; digest = binary_hash(checkpoint)
    if digest != assessment['restart']['sha256']:
        raise ValueError('Endpoint identity differs')
    mesh = source/'mesh.su2'
    if not mesh.exists():
        mesh.write_bytes(gzip.decompress((source/'mesh.su2.gz').read_bytes()))
    if binary_hash(mesh) != spec['mesh_sha256']:
        raise ValueError('Mesh differs')
    config = root/'restart_probe_input.cfg'
    if config.exists() or (root/'restart_probe').exists():
        raise ValueError('Refusing to overwrite restart probe')
    text, count = re.subn(r'^OUTPUT_FILES\s*=.*$', 'OUTPUT_FILES= (SURFACE_PARAVIEW_ASCII)',
                         (source/'case.cfg').read_text(), flags=re.MULTILINE)
    if count != 1:
        raise ValueError('Output option absent or duplicated')
    config.write_text(text)
    registration = {'source_checkpoint_sha256': digest, 'source_completed_updates': spec['updates'],
                    'extra_probe_updates': 1, 'comparison_scope': 'Restart import and finite next history only; no bitwise continuous-trajectory claim'}
    (root/'restart_probe_spec.json').write_text(json.dumps(registration, indent=2)+'\n')
    result = run(EXECUTABLE, config, mesh, root/'restart_probe', iterations=1,
                 threads=1, timeout_s=180, restart_source=checkpoint,
                 iteration_offset=spec['updates'], history_fields=HISTORY)
    shutil.copyfile(source/'mesh.su2.gz', root/'restart_probe/mesh.su2.gz')
    with (root/'.gitignore').open('a') as stream:
        stream.write('/restart_probe/mesh.su2\n')
    report = {'restart_load_and_update_completed': result['status'] == 'batch_completed' and result['history_rows'] == 1,
              'endpoint_preserved': binary_hash(checkpoint) == digest,
              'copied_restart_input_matches_endpoint': binary_hash(root/'restart_probe/restart_input.dat') == digest,
              'source_completed_updates': spec['updates'], 'probe_endpoint_update_count': spec['updates']+1,
              'continuous_restart_trajectory_qualified': False,
              'aerodynamic_validated': False, 'actual_design_eligible': False}
    (root/'restart_readiness.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))
    if not all(report[k] for k in ['restart_load_and_update_completed', 'endpoint_preserved', 'copied_restart_input_matches_endpoint']):
        raise RuntimeError('Restart probe did not meet its limited checks')


if __name__ == '__main__':
    import sys
    verify(sys.argv[1])
