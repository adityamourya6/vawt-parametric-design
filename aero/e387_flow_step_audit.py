"""Pin tagged flow-step source and register a bounded warm-start sensitivity."""
import hashlib
import json
from pathlib import Path
import urllib.request
from aero.e387_nearwall_audit import SOURCE
from aero.su2_backend import binary_hash
from aero.su2_continuation_report import options

FILES={
    'include/solvers/CFVMFlowSolverBase.hpp':('496938310d2c746ad0e31222d23fd9478ab98ced6795f76c8c7ff85aa3f2d063',[(426,440),(481,496),(553,570),(976,992)]),
    'src/solvers/CEulerSolver.cpp':('a02047d187aeb4dcd5dffadbce9c21243ace41df79f806e58091b99b3465dc20',[(1758,1812),(2518,2538)]),
}


def audit(destination):
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    excerpts=[]
    for relative,(expected,ranges) in FILES.items():
        url='https://raw.githubusercontent.com/su2code/SU2/v8.6.0/SU2_CFD/'+relative
        raw=urllib.request.urlopen(url,timeout=60).read()
        if hashlib.sha256(raw).hexdigest()!=expected:raise ValueError('Tagged source differs: '+relative)
        lines=raw.decode().splitlines()
        excerpts.append({'url':url,'sha256':expected,'excerpts':[
            {'first_line':a,'last_line':b,'text':'\n'.join(lines[a-1:b])} for a,b in ranges]})
    cfg=options(SOURCE/'case.cfg')
    expected={'CFL_NUMBER':'2.0','CFL_ADAPT':'NO','CFL_REDUCTION_TURB':'1.0',
              'TIME_DISCRE_FLOW':'EULER_IMPLICIT','LOW_MACH_PREC':'YES',
              'LINEAR_SOLVER_ITER':'80','LINEAR_SOLVER_ERROR':'1E-6'}
    if any(cfg.get(k)!=v for k,v in expected.items()):raise ValueError('Source configuration differs')
    prior=json.loads(Path('output/e387_nearwall_audit/20261117/state1409/analysis.json').read_text())
    protected={name:binary_hash(SOURCE/name) for name in prior['source_sha256']}
    if protected!=prior['source_sha256']:raise ValueError('Audited state changed')
    report={'source':str(SOURCE),'source_sha256':protected,'source_completed_updates':1409,
            'tagged_sources':excerpts,'checked_options':expected,
            'flow_dt_formula':'min(CFL*V/lambda_inv, CFL*0.25*V^2/lambda_visc, MAX_DELTA_TIME) for nonzero-volume viscous nodes before other applicable marching/periodic adjustments',
            'implicit_diagonal':'V/dt, or the low-Mach preconditioner block built with V/dt when active',
            'hypothesis':'A moderate flow-CFL increase may accelerate coupled settling, but reduces pseudo-time diagonal dominance and can increase inner effort. Test; do not assume improvement.',
            'trial':{'cases':{'cfl2':2.0,'cfl5':5.0},'updates_each':20,'timeout_s_each':1200,
                     'threads':1,'inner_tolerance':1e-6,'inner_cap':80,
                     'stop_rule':'Existing automatic five-consecutive inner-target misses/nonfinite-history guard',
                     'only_pair_option_change':'CFL_NUMBER',
                     'decision':'Any inner-target misses prevent numerical candidate promotion. Retain finite/sign checks, compare residual/force/wall evolution and runtime. Short probes cannot qualify original three-window screen.'},
            'qualified_coefficients':None,'aerodynamic_validated':False,'actual_design_eligible':False,
            'limits':'Tagged-source correspondence, not independent binary-build equivalence. No local dt or matrix reconstruction; unclipped same-state dt scales with CFL, but evolving/capped states need not. Fixed scalar ratio also changes scalar dt; this is not momentum-only or physical-time acceleration. No cause established.'}
    (root/'audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'sources_verified':len(excerpts),'source_completed_updates':1409,'trial':report['trial']},indent=2))


if __name__=='__main__':
    import sys
    audit(sys.argv[1])
