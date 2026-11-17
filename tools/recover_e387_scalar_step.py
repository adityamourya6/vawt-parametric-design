"""Recover execution timeouts without changing CFD inputs or resampling bad numerics."""
import gzip
import json
from pathlib import Path
import shutil
from aero.e387_scalar_step_comparison import compare,SOURCE
from aero.e387_preconditioned_long import history_guard
from aero.su2_backend import binary_hash,read_history,run
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE,EXPECTED_BINARY

ATTEMPT=Path('output/e387_scalar_step_comparison/20261116/matched100')


def rerun(root,label):
    old=ATTEMPT/label;old_batch=json.loads((old/'run.json').read_text())
    if not old_batch['timed_out']:raise ValueError('Only execution timeouts are rerun; retain numerical failures')
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable differs')
    if binary_hash(old/'restart_input.dat')!=binary_hash(SOURCE/'restart_flow.dat'):raise ValueError('Initial state differs')
    mesh=root/'mesh.su2'
    if not mesh.exists():mesh.write_bytes(gzip.decompress((old/'mesh.su2.gz').read_bytes()))
    if binary_hash(mesh)!=old_batch['input_sha256']['mesh.su2']:raise ValueError('Mesh differs')
    print('Recovering '+label+' with unchanged100-update case and3600s execution budget',flush=True)
    batch=run(EXECUTABLE,old/'case.cfg',mesh,root/label,iterations=100,threads=1,timeout_s=3600,
              restart_source=old/'restart_input.dat',iteration_offset=1309,history_fields=HISTORY,stop_condition=history_guard)
    shutil.copyfile(old/'mesh.su2.gz',root/label/'mesh.su2.gz')
    before=read_history(old/'history.csv');after=read_history(root/label/'history.csv')
    checks={'case_bytes_identical':binary_hash(old/'case.cfg')==binary_hash(root/label/'case.cfg'),
            'input_state_identical':binary_hash(old/'restart_input.dat')==binary_hash(root/label/'restart_input.dat'),
            'prior_complete_records':len(before),'new_complete_records':len(after),
            'prior_history_prefix_exact':len(after)>=len(before) and after[:len(before)]==before,
            'completed_requested_budget':batch['status']=='batch_completed' and len(after)==100}
    checks['replay_verified']=all(checks[k] for k in ['case_bytes_identical','input_state_identical','prior_history_prefix_exact','completed_requested_budget'])
    (root/(label+'_replay.json')).write_text(json.dumps(checks,indent=2)+'\n')
    if not checks['replay_verified']:raise ValueError('Recovery incomplete/nonreproducible; evidence retained')
    return checks


def control(destination):
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    (root/'.gitignore').write_text('/mesh.su2\n/r1/mesh.su2\n/r2/mesh.su2\n')
    spec=json.loads((ATTEMPT/'experiment.json').read_text());spec.pop('timeout_seconds_each',None)
    spec['recovery']={'reason':'Original control timed out after88 finite records; all recorded inner targets pass.',
                      'attempt':str(ATTEMPT),'failed_control_record_sha256':binary_hash(ATTEMPT/'r1/run.json'),
                      'requested_timeout_seconds':3600,
                      'execution':'Replacement control may overlap original candidate, each single-threaded; no timing/speedup comparison.',
                      'candidate_rule':'Reuse a completed or numerically failed candidate unchanged. Rerun only if it timed out; exact old prefix required for every timeout recovery.',
                      'limits':'Operational budget revision only; same100 updates, case bytes and input state. Preserve every failed attempt and all original qualification gates.'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    print(json.dumps(rerun(root,'r1'),indent=2))


def finish(destination):
    root=Path(destination)
    if not json.loads((root/'r1_replay.json').read_text())['replay_verified']:raise ValueError('Control recovery not verified')
    if not (ATTEMPT/'comparison.json').exists():raise ValueError('Original candidate/campaign still incomplete')
    compare(ATTEMPT)  # Derived diagnostics only; raw attempts and input identities stay intact.
    original=json.loads((ATTEMPT/'r2/run.json').read_text())
    if original['timed_out']:
        provenance={'mode':'timeout_recovery','requested_timeout_seconds':3600,'replay':rerun(root,'r2')}
    else:
        names=['case.cfg','history.csv','run.json','restart_input.dat','restart_flow.dat','surface_flow.vtk',
               'restart_flow_000099.dat','surface_flow_000099.vtk','forces_breakdown.dat']
        before={name:binary_hash(ATTEMPT/'r2'/name) for name in names if (ATTEMPT/'r2'/name).exists()}
        shutil.copytree(ATTEMPT/'r2',root/'r2',ignore=shutil.ignore_patterns('mesh.su2'))
        if any(binary_hash(root/'r2'/name)!=sha for name,sha in before.items()):raise ValueError('Cached candidate copy differs')
        provenance={'mode':'cached_original_candidate','requested_timeout_seconds':900,'input_and_record_sha256':before,
                    'status':original['status'],'limits':'A numerical failure is retained, never rerun just to obtain a favorable result.'}
    (root/'candidate_provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
    report=compare(root)
    print(json.dumps({'candidate_provenance':provenance['mode'],'cases':{k:v['batch_status'] for k,v in report['cases'].items()},
                      'candidate_minus_control_final_ten_log_means':report['candidate_minus_control_final_ten_log_means']},indent=2))


if __name__=='__main__':
    import sys
    {'control':control,'finish':finish}[sys.argv[1]](sys.argv[2])
