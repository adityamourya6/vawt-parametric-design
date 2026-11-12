"""Azimuthal refinement of the explicitly constrained compatibility fixture."""
import hashlib
import json
from pathlib import Path
from aero.qblade_downstream_audit import compatibility_replay

OUTPUT=Path('output/qblade_refinement/20261111')
GRIDS=(72,144,288,576,1152)
TSRS=(2.,2.5,3.)
# Numerical screening only: two successive refinements each below 0.5%.
SCREEN_PERCENT=.5


def refinement(output=OUTPUT):
    output.mkdir(parents=True,exist_ok=False)
    rows=[]
    for tsr in TSRS:
        previous=None; changes=[]
        for count in GRIDS:
            result=compatibility_replay(tsr,count)
            (output/f'tsr_{tsr:g}_n{count}.json').write_text(json.dumps(result,indent=2)+'\n')
            cp=result['cp']
            change=None if cp is None or previous is None else 100*abs(cp-previous)/abs(cp)
            roots=[abs(c['residual']) for c in result['cells'] if c['status']=='residual_root']
            row={'tsr':tsr,'azimuth_cells':count,'status':result['status'],'cp':cp,
                'successive_cp_change_percent':change,'constrained_cells':result.get('constrained_cells'),
                'max_root_residual':max(roots,default=None),'completed_cells':len(result['cells']),
                'reason':result.get('reason')}
            rows.append(row); print(json.dumps(row),flush=True)
            changes.append(change);previous=cp
        passed=all(c is not None and c<SCREEN_PERCENT for c in changes[-2:])
        for row in rows:
            if row['tsr']==tsr:row['two_finest_steps_screen_passed']=passed
    summary={'grids':list(GRIDS),'successive_cp_screen_percent':SCREEN_PERCENT,
        'criterion_scope':'Two finest successive changes, relative to finer Cp; engineering numerical screen, not uncertainty bound or physical validation',
        'rows':rows,'all_tsr_numerical_screen_passed':all(r['two_finest_steps_screen_passed'] for r in rows),
        'aerodynamic_validated':False,'actual_design_eligible':False,
        'source_sha256_lf':{name:hashlib.sha256(Path(name).read_text().encode()).hexdigest() for name in ['aero/qblade_refinement.py','aero/qblade_downstream_audit.py']}}
    (output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    return summary


if __name__=='__main__':refinement()
