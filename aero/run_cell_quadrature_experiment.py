"""Matched full-rotor integration experiment; no clipping or physics changes.

python -m aero.run_cell_quadrature_experiment NEW_OUTPUT_DIRECTORY
"""
import json
from pathlib import Path
import sys
from aero.momentum import MODEL,CONTINUOUS_MODEL
from aero.run_dms_development import run


def experiment(destination):
    out=Path(destination);out.mkdir(parents=True,exist_ok=False);summary=[]
    for model,label in [(MODEL,'piecewise'),(CONTINUOUS_MODEL,'continuous')]:
        for order in [1,4,8]:
            folder=out/f'{label}_order{order}'
            rows=run(folder,model,order)
            for row in rows:
                data=json.loads((folder/(row['case']+'.json')).read_text())
                failed=data['cells'][-1]
                summary.append({**row,'closure_label':label,'quadrature_order':order,
                    'failed_side':failed['side'] if data['status']!='converged' else None,
                    'failed_theta_rad':failed['theta_rad'] if data['status']!='converged' else None,
                    'sampled_residual_min':failed.get('sampled_residual_min'),
                    'sampled_residual_max':failed.get('sampled_residual_max'),
                    'failure_reason':failed.get('reason')})
            (out/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False))
    return summary


def domain_extension(destination):
    out=Path(destination);out.mkdir(parents=True,exist_ok=False);summary=[]
    for limit in [.99,.999]:
        folder=out/f'continuous_order8_amax_{limit}'
        rows=run(folder,CONTINUOUS_MODEL,8,limit)
        summary.extend([{**row,'a_max':limit} for row in rows])
        (out/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False))
    return summary


if __name__=='__main__':
    function=domain_extension if len(sys.argv)>2 and sys.argv[2]=='extension' else experiment
    function(sys.argv[1])
