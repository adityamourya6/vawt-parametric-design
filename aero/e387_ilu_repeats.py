"""Prospective three-pair serial timing test; old joint-screen result is immutable."""
import contextlib
import gzip
import io
import json
import math
from pathlib import Path
import shutil
import statistics
import time
from aero.e387_ilu_probe import SOURCE,configuration,analyze as analyze_pair
from aero.e387_preconditioned_long import history_guard
from aero.su2_backend import binary_hash,read_history,run
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE,EXPECTED_BINARY

PREVIOUS=Path('output/e387_ilu_probe/20261118/matched10')
ORDERS=[['lu_sgs','ilu0'],['ilu0','lu_sgs'],['lu_sgs','ilu0']]


def timing_decision(pairs):
    """Runtime is the cost outcome; counts are descriptive across preconditioners."""
    times_valid=all(all(math.isfinite(p[k]) and p[k]>0 for k in ['lu_seconds','ilu_seconds']) for p in pairs)
    valid=len(pairs)==3 and times_valid and all(p['valid'] for p in pairs)
    ratios=[p['ilu_seconds']/p['lu_seconds'] for p in pairs] if times_valid else []
    median=statistics.median(ratios) if ratios else None
    all_faster=len(ratios)==3 and all(v<1 for v in ratios)
    material=median is not None and median<=.8
    return {'complete_valid_three_pairs':valid,'paired_runtime_ratios_ilu_over_lu':ratios,
            'median_paired_ratio':median,'median_paired_time_reduction_fraction':1-median if median is not None else None,
            'ilu_faster_in_every_pair':all_faster,'median_reduction_at_least20percent':material,
            'repeat_timing_screen_passed':bool(valid and all_faster and material),
            'scope':'Three alternating-order serial pairs, not a statistical confidence bound, universal speedup or outer-convergence result.'}


def prepare(destination):
    previous=json.loads((PREVIOUS/'experiment.json').read_text())
    measured=json.loads((PREVIOUS/'analysis.json').read_text())
    if not all(c['feasible'] for c in measured['cases'].values()):raise ValueError('Prior feasibility missing')
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable changed')
    for name,sha in previous['source_sha256'].items():
        if binary_hash(SOURCE/name)!=sha:raise ValueError('Original common source changed')
    names=['analysis.json','experiment.json','tagged_sources.json']
    names += [label+'/'+name for label in ['lu_sgs','ilu0'] for name in ['case.cfg','history.csv','restart_flow.dat']]
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    (root/'.gitignore').write_text('mesh.su2\n')
    spec={'source':str(SOURCE),'source_sha256':previous['source_sha256'],
          'source_analysis_sha256':previous['source_analysis_sha256'],
          'previous':str(PREVIOUS),'previous_sha256':{n:binary_hash(PREVIOUS/n) for n in names},
          'mesh_sha256':previous['mesh_sha256'],'executable_sha256':EXPECTED_BINARY,
          'orders':ORDERS,'updates_each':10,'threads':1,'timeout_s_each':300,
          'hypothesis':'Test whether the prior single-pair ILU runtime reduction repeats under alternating serial order at the same source state and unchanged tolerance.',
          'numerical_gates':'Every run completes10 finite consecutive records with zero inner misses, fixed CFL20, finite/sign endpoints, matching base/numbered identities, common input and exact prior same-preconditioner ten-record replay. Each pair meets prior force1e-5/native1e-4/wallCpCf1e-3 consistency screens.',
          'timing_gates':'All3 pairs valid; ILU faster in each; median(ILU/LU_SGS paired wall-time ratios)<=0.8. Iteration counts are descriptive, not a selection gate.',
          'measurement':'perf_counter around the identical backend invocation, including import/output, excluding subsequent mesh compression copy and analysis. One thread per run; six solver invocations strictly serial. Initial inventory found no active SU2 worker; unrelated system activity remains uncontrolled.',
          'order_limit':'Three pairs alternate AB/BA/AB: two LU-first and one ILU-first. This is partial counterbalancing, not exact order balance or enough repeats for a reliable confidence interval.',
          'stop_rule':'Each independent attempt retains existing five-consecutive-inner-miss/nonfinite/malformed guard plus10 updates/300 seconds. All starts use protected source, never another attempt endpoint; preserve failed evidence.',
          'decision':'Only an experimental cost candidate if prospective gates pass. Do not rewrite prior failed joint screen. No production-default, physical, polar or optimization release; no automatic long-run extension.'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    shutil.copyfile(PREVIOUS/'tagged_sources.json',root/'tagged_sources.json')
    mesh=root/'mesh.su2';mesh.write_bytes(gzip.decompress((SOURCE/'mesh.su2.gz').read_bytes()))
    if binary_hash(mesh)!=spec['mesh_sha256']:raise ValueError('Mesh changed')
    for i,order in enumerate(ORDERS,1):
        pair=root/f'pair{i:02d}';pair.mkdir()
        # Reuse the existing verified numeric comparison, then discard its old
        # cost-selector output on these NEW data. The historical archive is untouched.
        local={**previous,'execution_order':order,'selection_protocol':'../experiment.json; prior count-based selector does not govern this new experiment'}
        (pair/'experiment.json').write_text(json.dumps(local,indent=2)+'\n')
        for label,prec in previous['cases'].items():
            (pair/(label+'_input.cfg')).write_text(configuration((SOURCE/'case.cfg').read_text(),prec))


def protected(destination):
    spec=json.loads((Path(destination)/'experiment.json').read_text())
    checks={'source/'+n:binary_hash(SOURCE/n)==sha for n,sha in spec['source_sha256'].items()}
    checks.update({'previous/'+n:binary_hash(PREVIOUS/n)==sha for n,sha in spec['previous_sha256'].items()})
    checks['source_analysis']=binary_hash(SOURCE.parent/'analysis.json')==spec['source_analysis_sha256']
    if not all(checks.values()):raise ValueError('Protected source/prior experiment changed')
    return checks


def run_pair(destination,index):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text())
    if index not in [1,2,3]:raise ValueError('Unregistered pair')
    pair=root/f'pair{index:02d}';local=json.loads((pair/'experiment.json').read_text())
    if local['execution_order']!=spec['orders'][index-1]:raise ValueError('Pair order changed')
    order=[]
    for label in spec['orders'][index-1]:
        protected(root)
        if binary_hash(EXECUTABLE)!=spec['executable_sha256'] or binary_hash(root/'mesh.su2')!=spec['mesh_sha256']:
            raise ValueError('Executable/mesh changed')
        prec=local['cases'][label]
        if (pair/(label+'_input.cfg')).read_text()!=configuration((SOURCE/'case.cfg').read_text(),prec):raise ValueError('Prepared configuration changed')
        start=time.perf_counter()
        r=run(EXECUTABLE,pair/(label+'_input.cfg'),root/'mesh.su2',pair/label,iterations=10,threads=1,timeout_s=300,
              restart_source=SOURCE/'restart_flow.dat',iteration_offset=301,history_fields=HISTORY,stop_condition=history_guard)
        end=time.perf_counter()
        (pair/label/'timing.json').write_text(json.dumps({'seconds':end-start},indent=2)+'\n')
        shutil.copyfile(SOURCE/'mesh.su2.gz',pair/label/'mesh.su2.gz')
        order.append({'label':label,'start_perf_counter':start,'end_perf_counter':end,'status':r['status']})
        (pair/'execution.json').write_text(json.dumps(order,indent=2)+'\n')
        print(f'pair{index:02d}/{label}: '+r['status'],flush=True)
    with contextlib.redirect_stdout(io.StringIO()):r=analyze_pair(pair)
    consistency=r.pop('decision')['short_trajectory_consistency'] if r['comparison'] else False
    r['short_trajectory_consistency']=consistency
    replay={label:read_history(pair/label/'history.csv')==read_history(PREVIOUS/label/'history.csv') for label in local['cases']}
    r['exact_prior_history_replay']=replay
    r['valid_pair']=bool(consistency and all(replay.values()) and all(c['feasible'] for c in r['cases'].values()))
    r['selection_scope']='New prospective aggregate runtime policy only; old joint iteration/time screen is not applied to these new data.'
    (pair/'analysis.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({'pair':index,'valid':r['valid_pair'],'replay':replay,
                     'seconds':{k:c['seconds'] for k,c in r['cases'].items()}},indent=2),flush=True)


def analyze(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text());pairs=[];prior_end=None
    for i,order in enumerate(spec['orders'],1):
        folder=root/f'pair{i:02d}'
        if not (folder/'analysis.json').exists():continue
        r=json.loads((folder/'analysis.json').read_text());execution=json.loads((folder/'execution.json').read_text())
        if [v['label'] for v in execution]!=order or execution[1]['start_perf_counter']<execution[0]['end_perf_counter']:
            raise ValueError('Serial order mismatch')
        if prior_end is not None and execution[0]['start_perf_counter']<prior_end:raise ValueError('Pairs overlap')
        prior_end=execution[-1]['end_perf_counter']
        pairs.append({'pair':i,'order':order,'valid':r['valid_pair'],
                      'lu_seconds':r['cases']['lu_sgs']['seconds'],'ilu_seconds':r['cases']['ilu0']['seconds'],
                      'flow_iteration_totals':{k:c['flow_linear_total'] for k,c in r['cases'].items()},
                      'exact_prior_replay':r['exact_prior_history_replay']})
    result={'pairs':pairs,'decision':timing_decision(pairs),'protected':protected(root),
            'production_setting_promoted':False,'qualified_coefficients':None,'aerodynamic_validated':False,
            'actual_design_eligible':False,'limits':spec['order_limit']}
    (root/'analysis.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'pairs':pairs,'decision':result['decision']},indent=2))
    return result


if __name__=='__main__':
    import sys
    if sys.argv[1]=='run':run_pair(sys.argv[2],int(sys.argv[3]))
    else:{'prepare':prepare,'analyze':analyze}[sys.argv[1]](sys.argv[2])
