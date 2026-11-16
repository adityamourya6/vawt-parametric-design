"""Verify guarded process execution against the exact three-update I/O replay."""
import gzip
import json
from pathlib import Path
import shutil
from aero.e387_preconditioned_long import monitor, history_guard
from aero.su2_backend import binary_hash,read_history,run
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE,EXPECTED_BINARY

SOURCE=Path('output/e387_checkpoint_policy/20261116/matched3/numbered')


def verify(destination):
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    (root/'.gitignore').write_text('/mesh.su2\n/run/mesh.su2\n')
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable differs')
    protected={name:binary_hash(SOURCE/name) for name in ['case.cfg','history.csv','restart_input.dat','restart_flow.dat','surface_flow.vtk']}
    cached=json.loads((SOURCE/'run.json').read_text()); mesh=root/'mesh.su2'
    mesh.write_bytes(gzip.decompress((SOURCE/'mesh.su2.gz').read_bytes()))
    if binary_hash(mesh)!=cached['input_sha256']['mesh.su2']:raise ValueError('Mesh differs')
    spec={'source':str(SOURCE),'source_sha256':protected,'mesh_sha256':binary_hash(mesh),'executable_sha256':EXPECTED_BINARY,
          'updates':3,'threads':1,'source_completed_updates':1008,'acceptance':'Exact histories and native/wall endpoint file hashes with same source/settings, guard invoked and no stop/target misses. No physical qualification.'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    observations=[]
    def guard(folder):
        state=monitor(folder);observations.append({'complete_records':state['complete_records'],'longest_inner_miss_streak':state['longest_inner_miss_streak']})
        return history_guard(folder)
    print('Running guarded three-update exact replay',flush=True)
    batch=run(EXECUTABLE,SOURCE/'case.cfg',mesh,root/'run',iterations=3,threads=1,timeout_s=300,
              restart_source=SOURCE/'restart_input.dat',iteration_offset=1008,history_fields=HISTORY,stop_condition=guard)
    shutil.copyfile(SOURCE/'mesh.su2.gz',root/'run/mesh.su2.gz')
    equal={name:binary_hash(SOURCE/name)==binary_hash(root/'run'/name) for name in ['restart_flow.dat','surface_flow.vtk']}
    rows=read_history(root/'run/history.csv')
    preserved={name:binary_hash(SOURCE/name)==sha for name,sha in protected.items()}
    passed=batch['status']=='batch_completed' and len(rows)==3 and rows==read_history(SOURCE/'history.csv') and all(equal.values()) and bool(observations) and all(preserved.values())
    report={'guarded_replay_verified':passed,'endpoint_hashes_equal':equal,'histories_equal':rows==read_history(SOURCE/'history.csv'),
            'guard_observations':observations,'source_preserved':preserved,'qualified_coefficients':None,
            'aerodynamic_validated':False,'actual_design_eligible':False,'limits':'Three-update process-control replay only; future stop paths covered separately by unit tests.'}
    (root/'analysis.json').write_text(json.dumps(report,indent=2)+'\n')
    if not passed:raise ValueError('Guarded replay failed; retain evidence')
    print(json.dumps({'guarded_replay_verified':passed,'guard_polls':len(observations)},indent=2))


if __name__=='__main__':
    import sys
    verify(sys.argv[1])
