"""Matched optional-closure experiment. Default production policy unchanged.

python -m aero.run_closure_experiment NEW_OUTPUT_DIRECTORY
"""
import json
from pathlib import Path
import sys
from aero.benchmark_polars import NACA0021Fixture
from aero.dms import solve_induction
from aero.dms_cell_audit import scalar_loading
from aero.momentum import MODEL,CONTINUOUS_MODEL
from aero.run_dms_development import run


def experiment(destination):
    out=Path(destination);out.mkdir(parents=True,exist_ok=False)
    piecewise=run(out/'piecewise',MODEL)
    continuous=run(out/'continuous',CONTINUOUS_MODEL)
    polar=NACA0021Fixture();frozen=[]
    for path in sorted(Path('output/aero_dms_cell_audit/20261111/checked').glob('*.json')):
        data=json.loads(path.read_text())
        if not isinstance(data,dict) or data.get('category')!='closure_branch_gap':continue
        def loading(a):return scalar_loading(data['inputs'],data['failed_cell'],a,polar,data['loading_factor'])['ct']
        frozen.append({'case':data['case'],'source':path.as_posix(),
            'piecewise':solve_induction(loading,closure_model=MODEL),
            'continuous':solve_induction(loading,closure_model=CONTINUOUS_MODEL),
            'scope':'Frozen inlet, single-cell mathematical comparison only; no rotor performance implied'})
    result={'piecewise':piecewise,'continuous':continuous,'frozen_cells':frozen,
        'default_closure_unchanged':True,'aerodynamic_validated':False}
    (out/'comparison.json').write_text(json.dumps(result,indent=2,allow_nan=False))
    return result


if __name__=='__main__':experiment(sys.argv[1])
