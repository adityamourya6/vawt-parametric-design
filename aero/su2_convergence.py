"""Steady E387 history screen: force stationarity plus flow/transition residuals."""
import json
from pathlib import Path
import numpy as np
from aero.su2_backend import read_history


def assess(rows,window=100):
    if type(window) is not int or window<10:raise ValueError('Window must be integer >=10')
    policy={'window':window,'required_windows':3,'force_relative_limit':.001,
        'force_normalization_floor':.001,'density_log10_rms_limit':-13.,'transition_log10_rms_limit':-6.}
    result={'policy':policy,'steady_history_screen_passed':False,'physical_validation':False,
        'qualified_polar_point':False,'diagnostic_means':None}
    required=['Inner_Iter','CL','CD','CMz','rms[Rho]','rms[LM_1]','rms[LM_2]']
    if len(rows)<3*window:return {**result,'reason':'Insufficient history for three nonoverlapping windows'}
    tail=rows[-3*window:]
    if any(any(key not in r for key in required) for r in tail):return {**result,'reason':'Required force/transition fields missing'}
    values=np.array([[r[key] for key in required] for r in tail])
    if not np.all(np.isfinite(values)) or not np.all(np.diff(values[:,0])==1):return {**result,'reason':'Nonfinite or nonconsecutive history'}
    forces={}
    for key in ['CL','CD','CMz']:
        x=np.array([r[key] for r in tail]);means=[float(np.mean(x[i*window:(i+1)*window])) for i in range(3)]
        scale=max(abs(means[-1]),policy['force_normalization_floor'])
        span=float(np.ptp(x[-window:])/scale);drift=float(max(abs(np.diff(means)))/scale)
        forces[key]={'window_means':means,'last_window_relative_span':span,'max_successive_relative_mean_change':drift,
            'passed':bool(max(span,drift)<policy['force_relative_limit'])}
    density=max(r['rms[Rho]'] for r in tail[-window:])
    transition=max(max(r['rms[LM_1]'],r['rms[LM_2]']) for r in tail[-window:])
    passed=all(f['passed'] for f in forces.values()) and density<=-13 and transition<=-6
    return {**result,'steady_history_screen_passed':bool(passed),'reason':'All declared history checks passed' if passed else 'Force stationarity and/or residual checks failed',
        'force_checks':forces,'max_final_window_density_log10_rms':density,'max_final_window_transition_log10_rms':transition,
        'diagnostic_means':{key:f['window_means'][-1] for key,f in forces.items()},
        'scope':'Steady numerical history only; no wall/mesh/domain/measurement validation or polar eligibility'}


def analyze(folder):
    folder=Path(folder);result=assess(read_history(folder/'history.csv'))
    (folder/'convergence.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


if __name__=='__main__':
    import sys
    print(json.dumps(analyze(sys.argv[1]),indent=2))
