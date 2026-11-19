"""Common-start ten-update CFL20/200 headroom check at a common cap200."""
import gzip
import hashlib
import json
from pathlib import Path
import re
import shutil
import time
import urllib.request
from aero.e387_ilu_probe import SOURCE
from aero.e387_checkpoint_continuation import snapshot
from aero.e387_preconditioned_long import history_guard
from aero.su2_backend import binary_hash,read_history,run
from aero.su2_continuation_report import options
from aero.su2_convergence import assess
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE,EXPECTED_BINARY
from aero.su2_surface_stabilization import wall_comparison

PILOT=Path('output/e387_ilu_probe/20261118/matched10/lu_sgs')
CASES={'cfl20':20.,'cfl200':200.}
FILES={
 'SU2_CFD/include/solvers/CFVMFlowSolverBase.hpp':('496938310d2c746ad0e31222d23fd9478ab98ced6795f76c8c7ff85aa3f2d063',[(553,574),(978,993)]),
 'Common/src/linear_algebra/CSysSolve.cpp':('c99cd7f7a37fa0fd9ab1784b36ce0a9de0cdd6e9c663e863cace78bf670df707',[(421,458),(1455,1465),(1533,1541)]),
 'Common/src/CConfig.cpp':('17cbab1350fe9d5f24cb61e8084d9a21fd7f749b5c1cc6776f148a17bf4ad1bf',[(1931,1944)])}


def configuration(text,cfl):
    if cfl not in CASES.values():raise ValueError('Unregistered CFL')
    for key,value in [('ITER','10'),('OUTPUT_WRT_FREQ','10'),('RESTART_SOL','YES'),('CFL_NUMBER',str(cfl)),('LINEAR_SOLVER_ITER','200')]:
        text,n=re.subn(r'^'+key+r'\s*=.*$',key+'= '+value,text,flags=re.M)
        if n!=1:raise ValueError('Missing/duplicate '+key)
    return text


def prepare(destination):
    before=json.loads((SOURCE.parent/'analysis.json').read_text())
    if not before['limited_numerical_checks_passed'] or binary_hash(SOURCE/'restart_flow.dat')!=before['snapshots'][-1]['restart']['sha256']:
        raise ValueError('Protected source not verified')
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable changed')
    root=Path(destination);root.mkdir(parents=True,exist_ok=False);(root/'.gitignore').write_text('mesh.su2\n')
    sources=[];cache=Path.home()/'AppData/Local/Temp/vawt_su2_860_audit'
    for rel,(sha,ranges) in FILES.items():
        url='https://raw.githubusercontent.com/su2code/SU2/v8.6.0/'+rel
        raw=urllib.request.urlopen(url,timeout=30).read()
        if hashlib.sha256(raw).hexdigest()!=sha or raw!=(cache/Path(rel).name).read_bytes():raise ValueError('Tagged source changed')
        lines=raw.decode().splitlines();sources.append({'url':url,'sha256':sha,'excerpts':[{'first_line':a,'last_line':b,'text':'\n'.join(lines[a-1:b])} for a,b in ranges]})
    (root/'tagged_sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    names=['case.cfg','restart_flow.dat','surface_flow.vtk','history.csv','run.json','mesh.su2.gz']
    spec={'source':str(SOURCE),'source_completed_updates':301,'source_sha256':{n:binary_hash(SOURCE/n) for n in names},
          'source_analysis_sha256':binary_hash(SOURCE.parent/'analysis.json'),'control_history_sha256':binary_hash(PILOT/'history.csv'),
          'executable_sha256':EXPECTED_BINARY,'mesh_sha256':json.loads((SOURCE/'run.json').read_text())['input_sha256']['mesh.su2'],
          'cases':CASES,'updates_each':10,'threads':1,'timeout_s_each':600,
          'hypothesis':'A larger local pseudo-time step reduces the V/dt contribution and may accelerate coupled outer adjustment, at the cost of harder implicit solves. Test fixed CFL200 headroom at unchanged tolerance before considering any long convergence run.',
          'cap_rationale':'Common cap200 replaces80 to give both branches the same larger solve budget; tolerance1e-6 remains unchanged. The CFL20 control must reproduce its prior cap80 ten-record history exactly. More allowed iterations are not a relaxed target.',
          'source_limits':'Earlier spectral reconstruction at lineage1733 showed acoustic/convective selection, not a proven cause or a classification of every current node. At a shared state both candidate time-step formulas scale with CFL before caps; check first history extrema ratios at the current source.',
          'acceptance':'Ten finite consecutive records, zero flow/SST/LM inner misses, fixed declared CFL, finite/sign endpoints, exact base/numbered identities, common starts and preserved sources. Control exact replay required; first Min/Max DT ratios must match10 within1e-8 relative. No favorable force/residual trend is fitted as a pass criterion.',
          'stop_rule':'Existing five-consecutive-inner-miss/nonfinite/malformed guard, solver failure,10 updates or600 seconds per branch. Any target miss rejects feasibility even if fewer than5 consecutive. No automatic extension.',
          'resources':'Initial inventory: no SU2 worker, about11.2GiB free RAM. FGMRES basis grows with cap; source accepts m<=1000. A cap200 can require about4.21GiB for V/Z arrays alone if all4+2+2 variables allocate201 vectors each. This is a planning estimate, not measured peak memory.',
          'execution':'Serial CFL20 then200, LU_SGS unchanged; no timing speedup inferred from one short pair.',
          'limits':'Higher flow CFL also changes scalar steps at factor1. This is neither momentum-only nor physical time. Larger motion/smaller drag do not prove convergence, accuracy or optimization gain. No production or physical release.'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    mesh=root/'mesh.su2';mesh.write_bytes(gzip.decompress((SOURCE/'mesh.su2.gz').read_bytes()))
    if binary_hash(mesh)!=spec['mesh_sha256']:raise ValueError('Mesh changed')
    for label,cfl in CASES.items():(root/(label+'_input.cfg')).write_text(configuration((SOURCE/'case.cfg').read_text(),cfl))


def protected(destination):
    spec=json.loads((Path(destination)/'experiment.json').read_text())
    checks={n:binary_hash(SOURCE/n)==sha for n,sha in spec['source_sha256'].items()}
    checks.update({'source_analysis':binary_hash(SOURCE.parent/'analysis.json')==spec['source_analysis_sha256'],
                   'prior_control_history':binary_hash(PILOT/'history.csv')==spec['control_history_sha256']})
    if not all(checks.values()):raise ValueError('Protected inputs changed')
    return checks


def run_cases(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text())
    for label,cfl in CASES.items():
        protected(root)
        if binary_hash(EXECUTABLE)!=spec['executable_sha256'] or binary_hash(root/'mesh.su2')!=spec['mesh_sha256']:raise ValueError('Executable/mesh changed')
        if (root/(label+'_input.cfg')).read_text()!=configuration((SOURCE/'case.cfg').read_text(),cfl):raise ValueError('Prepared input changed')
        print('Running '+label+' at common linear cap200',flush=True);start=time.perf_counter()
        result=run(EXECUTABLE,root/(label+'_input.cfg'),root/'mesh.su2',root/label,iterations=10,threads=1,timeout_s=600,
                   restart_source=SOURCE/'restart_flow.dat',iteration_offset=301,history_fields=HISTORY,stop_condition=history_guard)
        (root/label/'timing.json').write_text(json.dumps({'seconds':time.perf_counter()-start},indent=2)+'\n')
        shutil.copyfile(SOURCE/'mesh.su2.gz',root/label/'mesh.su2.gz')
        print(label+': '+result['status'],flush=True)


def analyze(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text());cases={};histories={}
    for label,cfl in CASES.items():
        folder=root/label;batch=json.loads((folder/'run.json').read_text());error=None;state=None;same=None
        try:rows=read_history(folder/'history.csv')
        except (ValueError,TypeError,AttributeError,FileNotFoundError) as exc:rows=[];error=str(exc)
        histories[label]=rows
        if binary_hash(folder/'restart_input.dat')!=spec['source_sha256']['restart_flow.dat']:raise ValueError('Common start differs')
        a,b=options(SOURCE/'case.cfg'),options(folder/'case.cfg')
        expected={'ITER','OUTPUT_WRT_FREQ','RESTART_SOL','LINEAR_SOLVER_ITER'}|({'CFL_NUMBER'} if cfl!=20 else set())
        if {k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}!=expected:raise ValueError('Unexpected setting differences')
        complete=batch['status']=='batch_completed' and len(rows)==10
        if complete:
            try:
                state=snapshot(folder,9,301)
                same={'restart':binary_hash(folder/'restart_flow.dat')==state['restart']['sha256'],'wall':binary_hash(folder/'surface_flow.vtk')==state['wall_sha256']}
            except (ValueError,FileNotFoundError) as exc:error=str(exc)
        misses={k:sum(v[k]>-6 for v in rows) for k in ['LinSolRes','LinSolResTurb','LinSolResTrans']}
        fixed=bool(rows) and all(v['Min CFL']==cfl and v['Max CFL']==cfl for v in rows)
        feasible=bool(complete and [v['Inner_Iter'] for v in rows]==list(range(10)) and fixed and state and all(state['state_sign_checks'].values()) and same and all(same.values()) and not any(misses.values()))
        cases[label]={'status':batch['status'],'stop_reason':batch.get('stop_reason'),'completed_updates':len(rows),'error':error,
                      'inner_misses':misses,'fixed_cfl_verified':fixed,'state':state,'base_equals_numbered':same,'feasible':feasible,
                      'flow_linear_range':[min(v['Linear_Solver_Iterations'] for v in rows),max(v['Linear_Solver_Iterations'] for v in rows)] if rows else None,
                      'seconds':json.loads((folder/'timing.json').read_text())['seconds'],'history_screen':assess(rows)}
    a,b=options(root/'cfl20/case.cfg'),options(root/'cfl200/case.cfg')
    if {k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}!={'CFL_NUMBER'}:raise ValueError('Unexpected paired changes')
    replay=histories['cfl20']==read_history(PILOT/'history.csv');ratios={};ratio_ok=False
    if all(histories.values()):
        ratios={k:histories['cfl200'][0][k]/histories['cfl20'][0][k] for k in ['Min DT','Max DT']}
        ratio_ok=all(abs(v/10-1)<=1e-8 for v in ratios.values())
    walls=None
    if all(c['state'] for c in cases.values()):walls=wall_comparison(root/'cfl20/surface_flow.vtk',root/'cfl200/surface_flow.vtk')
    r={'cases':cases,'control_cap80_history_exact':replay,'initial_dt_ratios':ratios,'initial_dt_scaling_verified':ratio_ok,
       'paired_wall_difference':walls,'candidate_feasible':bool(all(c['feasible'] for c in cases.values()) and replay and ratio_ok),
       'protected':protected(root),'candidate_promoted':False,'qualified_coefficients':None,'aerodynamic_validated':False,'actual_design_eligible':False,
       'limits':spec['limits']}
    (root/'analysis.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({'cases':{k:{f:c[f] for f in ['status','completed_updates','inner_misses','flow_linear_range','feasible']} for k,c in cases.items()},
                      'control_replay':replay,'dt_ratios':ratios,'candidate_feasible':r['candidate_feasible']},indent=2))
    return r


if __name__=='__main__':
    import sys
    {'prepare':prepare,'run':run_cases,'analyze':analyze}[sys.argv[1]](sys.argv[2])
