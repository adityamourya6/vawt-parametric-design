"""Replay the physically matched QBlade fixture with explicit method differences.

python -m aero.compare_qblade output/qblade_reference/20261111
"""
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from aero.dms import StraightRotor,straight_dms
from aero.momentum import MODEL,CONTINUOUS_MODEL
from aero.qblade_reference import QBladePolar,read_graph


def compare(root):
    root=Path(root);out=root/'python_replay';out.mkdir(exist_ok=False)
    rotor=StraightRotor(.0483,.16258,.02163,3)
    polar_path=root/'vendor_export/Polars/NACA_0021_MultiRePolar.plr'
    cp=read_graph(root/'cp_curve.txt')['curves'][0]
    induction=read_graph(root/'induction.txt')['curves']
    velocity=read_graph(root/'streamwise_velocity.txt')['curves']
    iterations=read_graph(root/'iterations.txt')['curves']
    quality=[]
    for j,(a,v,it) in enumerate(zip(induction,velocity,iterations)):
        if not np.array_equal(a[:,0],v[:,0]) or not np.array_equal(a[:,0],it[:,0]):raise ValueError('Inconsistent native export grids')
        quality.append({'curve_index':j,'expected_tsr_in_creation_order':float(cp[j,0]),
            'curve_mapping_scope':'QBlade export labels show wind, not TSR. Order follows the created sweep; per-curve identity not independently exported.',
            'samples':len(a),'max_iterations':float(max(it[:,1])),
            'iteration_limit_samples':int(np.count_nonzero(it[:,1]>=500)),
            'max_plotted_induction':float(max(a[:,1])),
            'max_global_induction_identity_error':float(max(abs(a[:,1]-(1-v[:,1]/3.1)))),
            'convergence_gate_passed':False,
            'reason':'No independent momentum-residual/mesh validation; some curves reach iteration ceiling. Plotted induction is normalized by global free stream, not downstream local inlet.'})
    rows=[]
    for interpolation in ['linear','log']:
        polar=QBladePolar(polar_path,interpolation)
        for closure,label in [(MODEL,'piecewise'),(CONTINUOUS_MODEL,'continuous')]:
            for tsr in [2.,2.5,3.]:
                result=straight_dms(rotor,polar,3.1,tsr,rho=1.225,mu=1.225*1.9964e-7,
                    streamtubes=36,closure_model=closure)
                result['comparison_inputs']={'rotor':asdict(rotor),'wind_m_s':3.1,'rho_kg_m3':1.225,
                    'kinematic_viscosity_m2_s':1.9964e-7,'tsr':tsr,
                    'reynolds_diameter':3.1*.0966/1.9964e-7,'re_interpolation':interpolation,
                    'polar_source':polar_path.as_posix(),'polar_sha256_lf':hashlib.sha256(polar_path.read_bytes().replace(b'\r\n',b'\n')).hexdigest()}
                result['method_match_status']='Inputs matched; momentum relation, induction acceptance and Re interpolation equivalence not established against QBlade. This is not an exact-method validation.'
                name=f'{label}_{interpolation}_tsr{tsr:g}'
                (out/(name+'.json')).write_text(json.dumps(result,indent=2,allow_nan=False))
                rows.append({'case':name,'tsr':tsr,'status':result['status'],
                    'cp':result['metrics']['cp'] if result['metrics'] else None,
                    'last_cell':result['cells'][-1],'actual_design_eligible':False})
    result={'qblade_reported_cp':cp.tolist(),'qblade_curve_quality':quality,'python_replay':rows,
        'benchmark_validation_passed':False,'scope':'First real matched-input external run. No claim of matched-method, experimental or actual-CAD aerodynamic validation.'}
    (root/'comparison.json').write_text(json.dumps(result,indent=2,allow_nan=False))
    return result


if __name__=='__main__':
    result=compare(sys.argv[1]);print(json.dumps({k:v for k,v in result.items() if k!='python_replay'},indent=2))
