"""Inventory short E387 transition-backend runs without promoting polar data."""
import json
from pathlib import Path
from aero.su2_backend import binary_hash,read_history

ROOT=Path('output/su2_low_re/20261111')
BASE='https://raw.githubusercontent.com/su2code/Tutorials/v8.6.0/compressible_flow/Transitional_Airfoil/Langtry_and_Menter/E387/'


def analyze(root=ROOT):
    rows=[]
    for name in ['sst_lm_21','sa_lm_21']:
        folder=root/name;history=read_history(folder/'history.csv')
        run=json.loads((folder/'run.json').read_text())
        rows.append({'case':name,'batch_status':run['status'],'threads':run['threads'],
            'last_iteration':history[-1]['Inner_Iter'],'transition_residual_fields':[k for k in history[-1] if 'LM_' in k],
            'final_diagnostic_history':history[-1],
            'converged_polar_point':False,'qualified_cl':None,'qualified_cd':None,
            'comparison_scope':'Published tutorials.py defaults to mpirun -n 2; this single-thread OMP startup is not a matching execution mode'})
    names=['ogrid_e387.su2','transitional_SST_LM_model_ConfigFile.cfg','transitional_SA_LM_model_ConfigFile.cfg']
    result={'benchmark':'Eppler E387 supplied transition tutorial','release_bundle':'v8.6.0',
        'conditions':{'Re':200000.,'Mach':.06,'angle_deg':2.,'freestream_turbulence_intensity_fraction':.001},
        'reference_input_sources':{name:{'url':BASE+name,'sha256':binary_hash(root/name)} for name in names},
        'harness_source':{'url':'https://raw.githubusercontent.com/su2code/SU2/v8.6.0/TestCases/tutorials.py','sha256':binary_hash(root/'tutorials.py')},
        'runs':rows,'transition_backend_execution_verified':all(r['batch_status']=='batch_completed' for r in rows),
        'physical_benchmark_passed':False,'actual_design_eligible':False,
        'next_required':['converged force/transition histories at original tutorial conditions','appropriate measured or independently verified E387 comparison',
            'mesh and farfield sensitivity','wall resolution and transition-location checks','model/inflow sensitivity before transferring to custom profiles'],
        'source_sha256':{name:binary_hash(name) for name in ['aero/su2_backend.py','aero/su2_low_re.py']}}
    (root/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


if __name__=='__main__':print(json.dumps(analyze(),indent=2))
