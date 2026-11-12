"""Analyze the controlled thread-count regression experiment at fixed index."""
import json
from pathlib import Path
from aero.su2_backend import read_history,binary_hash

ROOT=Path('output/su2_regression/20261111')
EXPECTED=[-6.814482,-6.001232,.531760,.008476]
KEYS=['rms[P]','rms[U]','CL','CD']


def analyze(root=ROOT):
    rows=[]
    for threads in [1,2]:
        folder=root/f'threads_{threads}'
        row=next(r for r in read_history(folder/'history.csv') if r['Inner_Iter']==20)
        actual=[row[k] for k in KEYS];errors=[abs(a-b) for a,b in zip(actual,EXPECTED)]
        rows.append({'threads':threads,'iteration':20,'observed':actual,'absolute_errors':errors,
            'passes_absolute_1e_minus5_screen':max(errors)<1e-5})
    result={'expected':EXPECTED,'fields':KEYS,'results':rows,
        'reference_source':'https://github.com/su2code/SU2/blob/v8.6.0/TestCases/serial_regression.py',
        'iteration_policy':'ITER=21 produces history index 20, matching official TestCase.adjust_iter test_iter+1',
        'serial_regression_passed':rows[0]['passes_absolute_1e_minus5_screen'],
        'physical_validation':False,'low_re_transition_qualified':False,
        'source_sha256':binary_hash('aero/su2_regression.py')}
    (root/'comparison.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


if __name__=='__main__':print(json.dumps(analyze(),indent=2))
