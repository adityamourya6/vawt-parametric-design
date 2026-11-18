"""Freeze and verify completed numbered states while the study continues."""
import json
from pathlib import Path
from aero.e387_acoustic_cfl_long import SOURCE,PILOT,INDICES
from aero.e387_checkpoint_continuation import snapshot
from aero.e387_preconditioned_long import monitor
from aero.su2_backend import binary_hash,read_history


def checkpoint(destination,index):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text())
    if index not in INDICES:raise ValueError('Undeclared checkpoint')
    for old in root.glob('verified_*/verification.json'):
        prior=json.loads(old.read_text())
        for label,state in prior['states'].items():
            if binary_hash(root/label/state['restart_file'])!=state['restart']['sha256'] or binary_hash(root/label/state['wall_file'])!=state['wall_sha256']:raise ValueError('Earlier checkpoint changed')
    for label in ['cfl2','cfl20']:
        records=monitor(root/label)['complete_records']
        if records<index+2 and not (records==301 and index==300 and (root/label/'run.json').exists()):raise ValueError('Wait until checkpoint writing has finished')
    out=root/f'verified_{index:06d}';out.mkdir(exist_ok=False);states={}
    for label in ['cfl2','cfl20']:
        folder=root/label;state=snapshot(folder,index,1733)
        if not all(state['state_sign_checks'].values()):raise ValueError('Checkpoint sign check failed')
        if binary_hash(folder/'restart_input.dat')!=spec['source_sha256']['restart_flow.dat']:raise ValueError('Initial state differs')
        frozen=out/(label+'_history.csv');frozen.write_bytes(b''.join((folder/'history.csv').read_bytes().splitlines(keepends=True)[:index+2]))
        rows=read_history(frozen)
        if len(rows)!=index+1 or [v['Inner_Iter'] for v in rows]!=list(range(index+1)):raise ValueError('Wrong frozen records')
        if rows[:10]!=read_history(PILOT/label/'history.csv'):raise ValueError('Pilot prefix differs')
        misses={key:sum(v[key]>-6 for v in rows) for key in ['LinSolRes','LinSolResTurb','LinSolResTrans']}
        state.update({'frozen_history_sha256':binary_hash(frozen),'linear_target_misses':misses})
        states[label]=state
    preserved={name:binary_hash(SOURCE/name)==sha for name,sha in spec['source_sha256'].items()}
    if not all(preserved.values()):raise ValueError('Protected source changed')
    result={'completed_branch_updates':index+1,'completed_lineage_updates':1733+index+1,'states':states,'source_preserved':preserved,
            'qualified_coefficients':None,'aerodynamic_validated':False,'actual_design_eligible':False,
            'limits':'Immutable native/wall and frozen-history evidence while paired continuous runs proceed. Finite/sign checks and pilot replay are not convergence or physical validation.'}
    (out/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'checkpoint':index,'completed_updates':index+1,'source_preserved':preserved,
        'inner_misses':{label:s['linear_target_misses'] for label,s in states.items()}},indent=2))
    return result


if __name__=='__main__':
    import sys
    checkpoint(sys.argv[1],int(sys.argv[2]))
