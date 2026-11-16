"""Record the shared SST/LM pseudo-step path before a matched factor1/2 test."""
import json
from pathlib import Path
from aero.su2_backend import binary_hash
from aero.su2_continuation_report import options

SOURCE=Path('output/e387_checkpoint_continuation/20261116/block01/run')
CACHE=Path('C:/Users/adity/AppData/Local/Temp/vawt_su2_860_audit')
FILES={
    'CConfig.cpp':('Common/src/CConfig.cpp',[(1945,1953)]),
    'CTurbSolver.hpp':('SU2_CFD/include/solvers/CTurbSolver.hpp',[(34,43)]),
    'CTurbSSTSolver.hpp':('SU2_CFD/include/solvers/CTurbSSTSolver.hpp',[(33,43)]),
    'CTransLMSolver.hpp':('SU2_CFD/include/solvers/CTransLMSolver.hpp',[(34,45)]),
    'CTurbSSTSolver.cpp':('SU2_CFD/src/solvers/CTurbSSTSolver.cpp',[(189,202)]),
    'CTransLMSolver.cpp':('SU2_CFD/src/solvers/CTransLMSolver.cpp',[(170,183)]),
    'CScalarSolver.inl':('SU2_CFD/include/solvers/CScalarSolver.inl',[(465,478),(493,521)]),
}


def audit(destination):
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    old=json.loads(Path('output/su2_linear_effort/20261115/fixed_step_cap20/scalar_timestep_source.json').read_text())
    for name in ['CScalarSolver.inl','CTransLMSolver.cpp']:
        if binary_hash(CACHE/name)!=next(e['sha256'] for e in old if e['url'].endswith('/'+name)):raise ValueError('Prior pinned source differs')
    sources=[]
    for name,(path,ranges) in FILES.items():
        lines=(CACHE/name).read_bytes().decode().splitlines()
        sources.append({'url':'https://raw.githubusercontent.com/su2code/SU2/v8.6.0/'+path,'sha256':binary_hash(CACHE/name),
                        'excerpts':[{'first_line':a,'last_line':b,'text':'\n'.join(lines[a-1:b])} for a,b in ranges]})
    cfg=options(SOURCE/'case.cfg')
    for key,value in {'CFL_NUMBER':'2.0','CFL_ADAPT':'NO','CFL_REDUCTION_TURB':'1.0','LOW_MACH_PREC':'YES','LINEAR_SOLVER_ITER':'80','LINEAR_SOLVER_ERROR':'1E-6'}.items():
        if cfg[key]!=value:raise ValueError('Current control policy differs')
    report={'sources':sources,'case':str(SOURCE/'case.cfg'),'case_sha256':binary_hash(SOURCE/'case.cfg'),
            'checkpoint_sha256':binary_hash(SOURCE/'restart_flow.dat'),'source_completed_updates':1309,
            'observed_control_options':{key:cfg[key] for key in ['CFL_NUMBER','CFL_ADAPT','CFL_REDUCTION_TURB','LOW_MACH_PREC','LINEAR_SOLVER_ITER','LINEAR_SOLVER_ERROR']},
            'source_path':'Both SST and LM derive through CTurbSolver from CScalarSolver; constructors set local scalar CFL=flow configured CFL*r. In the shown inherited step, dt_scalar=(CFL_scalar/CFL_flow)*dt_flow.',
            'hypothesis':'With adequate inner solves but slow wall/transition evolution, test a conservative shared scalar pseudo-step factor2 against1 from the same1309 state. No cause or eventual convergence assumed.',
            'trial':{'control_factor':1.,'candidate_factor':2.,'updates_each':100,'flow_cfl':2.,'threads':1,'linear_cap':80,'linear_target':1e-6,'timeout_seconds_each':900,
                     'stop_rule':'Automatic five-consecutive-inner-miss/nonfinite guard, solver failure, timeout or100 updates; retain failures.',
                     'decision':'Full force/residual/linear/wall histories and finite/sign states; no original gate relaxed and no100-sample branch qualifies a polar.'},
            'limits':'This changes both SST and LM numerical steps, not LM alone. Source-implied within-branch scalar/flow dt ratio is not an exported runtime scalar dt or equal physical time between branches. Fixed flow CFL does not freeze evolving local dt. Tagged source is not independent binary/source equivalence or a complete call-graph proof.',
            'qualified_coefficients':None,'aerodynamic_validated':False,'actual_design_eligible':False}
    (root/'audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ['observed_control_options','trial']},indent=2))


if __name__=='__main__':
    import sys
    audit(sys.argv[1])
