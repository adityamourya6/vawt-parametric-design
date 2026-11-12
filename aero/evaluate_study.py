"""Archive the evaluator API example and current accepted-design preflights."""
import json
from pathlib import Path
import sys
from aero.evaluator import FIXTURE, OperatingPoint, evaluate_fixture, preflight, _hash
from aero.match_qblade_cells import REFERENCE


def evaluate_study(destination):
    out=Path(destination);out.mkdir(parents=True,exist_ok=False)
    polar=REFERENCE/'vendor_export/Polars/NACA_0021_MultiRePolar.plr'
    operating=OperatingPoint(3.1,2.)
    result=evaluate_fixture(dict(FIXTURE),operating,polar,motion_sign=1)
    (out/'reference_example.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    rows=[]
    for source in sorted(Path('output/aero_foundation/20261109/accepted_sections').glob('doe*.json')):
        geometry=json.loads(source.read_text())
        # Provisional preflight point only; no operating approval or sign inferred.
        result=preflight(geometry,operating,polar_documents={},motion_sign=None)
        result['source_geometry']=str(source);result['source_sha256_lf']=_hash(source)
        (out/(source.stem+'.json')).write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
        rows.append({'case':source.stem,'status':result['status'],'shape_count':result['shape_count'],
            'blockers':result['blockers'],'metrics':result['metrics']})
    summary={'interface':'dms_evaluator_interface_v1','actual_designs':rows,
        'operating_point_scope':'Provisional input-check example; not approved physical conditions',
        'source_sha256_lf':{name:_hash(name) for name in ['aero/evaluator.py','aero/evaluate_study.py']},
        'actual_design_eligible':False}
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    return summary


if __name__=='__main__':print(json.dumps(evaluate_study(sys.argv[1]),indent=2))
