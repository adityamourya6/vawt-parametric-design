"""Immutable steady restart blocks and explicitly offset history stitching."""
import csv
import json
from pathlib import Path
from aero.su2_backend import run,read_history,binary_hash
from aero.su2_convergence import assess


def stitch(previous,current,offset):
    if not previous or not current:raise ValueError('Both histories required')
    if previous[-1]['Inner_Iter']+1!=offset or current[0]['Inner_Iter']!=0:
        raise ValueError('History/restart offset mismatch')
    if any(b['Inner_Iter']-a['Inner_Iter']!=1 for rows in [previous,current] for a,b in zip(rows,rows[1:])):
        raise ValueError('Nonconsecutive history')
    return [dict(r) for r in previous]+[{**r,'Inner_Iter':r['Inner_Iter']+offset} for r in current]


def continue_run(executable,previous_folder,destination,iterations=1001):
    previous=Path(previous_folder);out=Path(destination)
    prior=read_history(previous/('stitched_history.csv' if (previous/'stitched_history.csv').exists() else 'history.csv'))
    offset=int(prior[-1]['Inner_Iter'])+1
    result=run(executable,previous/'case.cfg',previous/'ogrid_e387.su2',out,
        iterations=iterations,timeout_s=2400,threads=1,
        restart_source=previous/'restart_flow.dat',iteration_offset=offset)
    current=read_history(out/'history.csv')
    joined=stitch(prior,current,offset)
    with (out/'stitched_history.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(joined[0]));writer.writeheader();writer.writerows(joined)
    assessment=assess(current)
    summary={'batch_status':result['status'],'iteration_offset':offset,'global_last_iteration':joined[-1]['Inner_Iter'],
        'current_block_history_screen':assessment,'stitched_history_screen':assess(joined),
        'source_history_sha256':binary_hash(previous/('stitched_history.csv' if (previous/'stitched_history.csv').exists() else 'history.csv')),
        'source_checkpoint_sha256':result['restart']['sha256'],
        'scope':'Steady checkpoint continuation; numerical initialization resets may differ from uninterrupted iteration',
        'aerodynamic_validated':False,'actual_design_eligible':False}
    (out/'continuation.json').write_text(json.dumps(summary,indent=2)+'\n')
    return summary


if __name__=='__main__':
    import sys
    print(json.dumps(continue_run(sys.argv[1],sys.argv[2],sys.argv[3]),indent=2))
