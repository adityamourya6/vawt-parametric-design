"""Fixed-physics stabilization assessment with regional and wall observations."""
import json
import re
from pathlib import Path
import numpy as np
from aero.su2_backend import binary_hash,read_history,run
from aero.su2_convergence import assess
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE,EXPECTED_BINARY
from aero.su2_regional_evolution import read_export,regional_comparison
from aero.su2_residual_hotspots import campaign as export_probe
from aero.su2_wall_probe import read_surface

SOURCE=Path('output/su2_linear_effort/20261115/regional_evolution/endpoint/probe')


def wall_comparison(initial_path,final_path):
    points,a=read_surface(initial_path);other,b=read_surface(final_path)
    if not np.array_equal(points,other):raise ValueError('Wall coordinates differ')
    keys=['Pressure_Coefficient','Skin_Friction_Coefficient','LM_gamma','LM_gamma_eff','Y_Plus']
    result={}
    for key in keys:
        x,y=a[key],b[key]
        result[key]={'max_absolute_change':float(np.max(np.abs(y-x))),
                     'relative_l2_change':float(np.linalg.norm(y-x)/max(np.linalg.norm(x),1e-30)),
                     'initial_range':[float(x.min()),float(x.max())],
                     'final_range':[float(y.min()),float(y.max())]}
    return {'wall_point_count':len(points),'fields':result,
            'scope':'Wall-field stability observations only; no fitted transition criterion or universal error tolerance'}


def campaign(destination):
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable differs')
    digest=binary_hash(SOURCE/'restart_flow.dat')
    spec={'source':str(SOURCE),'checkpoint_sha256':digest,'executable_sha256':EXPECTED_BINARY,
          'main_updates':300,'source_update_count':5507,'probe_updates_each':1,
          'comparison_separation_updates':300,'fixed_cfl':25.393,'linear_cap':20,'threads':1,
          'hypothesis':'Downstream adjustment may decay while near-airfoil force and wall fields approach stability',
          'acceptance':'Unchanged three-window force/residual screen; report wall/regional changes without inventing new pass tolerances',
          'limits':'One bounded interval; no mesh independence, experimental validation or actual-profile polar qualification'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    print('Exporting initial wall and regional observation',flush=True)
    export_probe(root/'initial',source=SOURCE,iteration_offset=5507,surface=True)
    text,n=re.subn(r'^OUTPUT_FILES\s*=.*$','OUTPUT_FILES= (RESTART)',
                   (SOURCE/'case.cfg').read_text(),flags=re.MULTILINE)
    if n!=1:raise ValueError('Output option missing')
    config=root/'main_input.cfg';config.write_text(text)
    print('Running 300 unchanged fixed-step stabilization updates',flush=True)
    result=run(EXECUTABLE,config,SOURCE/'ogrid_e387.su2',root/'interval',iterations=300,
               threads=1,timeout_s=900,restart_source=SOURCE/'restart_flow.dat',
               iteration_offset=5507,history_fields=HISTORY)
    if result['status']!='batch_completed' or result['history_rows']!=300:
        raise RuntimeError('Stabilization interval incomplete')
    print('Exporting endpoint wall and regional observation',flush=True)
    export_probe(root/'endpoint',source=root/'interval',iteration_offset=5807,surface=True)
    points,a=read_export(root/'initial');other,b=read_export(root/'endpoint')
    if not np.array_equal(points,other):raise ValueError('Volume coordinates differ')
    rows=read_history(root/'interval/history.csv')
    report={'history_screen':assess(rows),'regional_changes':regional_comparison(points,a,b),
            'wall_changes':wall_comparison(root/'initial/probe/surface_flow.vtk',root/'endpoint/probe/surface_flow.vtk'),
            'linear_target_misses':{key:sum(r[key]>-6 for r in rows)
                                    for key in ['LinSolRes','LinSolResTurb','LinSolResTrans']},
            'source_preserved':binary_hash(SOURCE/'restart_flow.dat')==digest,
            'aerodynamic_validated':False,'actual_design_eligible':False,'qualified_coefficients':None}
    (root/'assessment.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2),flush=True)


if __name__=='__main__':
    import sys
    campaign(sys.argv[1])
