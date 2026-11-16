"""Matched short replay verifies numbered steady outputs without split restarts."""
import gzip
import json
from pathlib import Path
import re
import shutil
import numpy as np
from aero.e387_measured_convergence import inspect_restart
from aero.su2_backend import binary_hash, read_history, run
from aero.su2_continuation_report import options
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE, EXPECTED_BINARY
from aero.su2_wall_probe import read_surface

SOURCE=Path('output/e387_preconditioned_long/20261116/block01/run')
CACHE=Path('C:/Users/adity/AppData/Local/Temp/vawt_su2_860_audit')
PROTECTED=['case.cfg','history.csv','restart_flow.dat','surface_flow.vtk','run.json']


def compare(root):
    root=Path(root); spec=json.loads((root/'experiment.json').read_text())
    histories={}; endpoints={}
    for label in ['control','numbered']:
        folder=root/label; batch=json.loads((folder/'run.json').read_text())
        if batch['status']!='batch_completed' or batch['history_rows']!=3: raise ValueError('Incomplete I/O replay')
        if binary_hash(folder/'restart_input.dat')!=spec['source_sha256']['restart_flow.dat']: raise ValueError('Initial state differs')
        histories[label]=read_history(folder/'history.csv')
        inspect_restart(folder/'restart_flow.dat',175775)
        endpoints[label]=np.frombuffer((folder/'restart_flow.dat').read_bytes(),dtype='<f8',count=1757750,offset=350)
    a,b=options(root/'control/case.cfg'),options(root/'numbered/case.cfg')
    differences={k:{'control':a.get(k),'numbered':b.get(k)} for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}
    if differences!={'OUTPUT_WRT_FREQ':{'control':'500','numbered':'1'},'WRT_RESTART_OVERWRITE':{'control':None,'numbered':'NO'},'WRT_SURFACE_OVERWRITE':{'control':None,'numbered':'NO'}}:
        raise ValueError('Unexpected output-policy changes')
    snapshots=[]
    files=sorted((root/'numbered').glob('restart_flow_*.dat'))
    if [p.name for p in files]!=['restart_flow_000001.dat','restart_flow_000002.dat']: raise ValueError('Unexpected snapshot numbering')
    for file in files:
        index=int(file.stem.rsplit('_',1)[1]); wall=root/'numbered'/f'surface_flow_{index:06d}.vtk'
        inspect_restart(file,175775); read_surface(wall)
        snapshots.append({'local_inner_iter':index,'completed_branch_updates':index+1,'completed_lineage_updates':1008+index+1,
                          'restart_file':file.name,'restart_sha256':binary_hash(file),'wall_file':wall.name,'wall_sha256':binary_hash(wall)})
    points,wall=read_surface(root/'control/surface_flow.vtk'); q,other=read_surface(root/'numbered/surface_flow.vtk')
    surface_equal=np.array_equal(points,q) and wall.keys()==other.keys() and all(np.array_equal(v,other[k]) for k,v in wall.items())
    last_native=files[-1]; last_wall=root/'numbered/surface_flow_000002.vtk'
    copied_final=(binary_hash(last_native)==binary_hash(root/'numbered/restart_flow.dat') and binary_hash(last_wall)==binary_hash(root/'numbered/surface_flow.vtk'))
    histories_equal=histories['control']==histories['numbered']; fields_equal=bool(np.array_equal(endpoints['control'],endpoints['numbered']))
    misses={label:{key:sum(r[key]>-6 for r in rows) for key in ['LinSolRes','LinSolResTurb','LinSolResTrans']} for label,rows in histories.items()}
    preserved={name:binary_hash(SOURCE/name)==sha for name,sha in spec['source_sha256'].items()}
    if not all(preserved.values()): raise ValueError('Source changed')
    report={'io_policy_verified':bool(histories_equal and fields_equal and surface_equal and copied_final and not any(v for branch in misses.values() for v in branch.values())),
            'histories_exactly_equal':histories_equal,'endpoint_fields_exactly_equal':fields_equal,'endpoint_surface_exactly_equal':bool(surface_equal),
            'final_numbered_copies_equal_base':copied_final,'snapshots':snapshots,'paired_option_differences':differences,
            'linear_target_misses':misses,'source_preserved':preserved,
            'long_run_expected_inner_indices':[100,200,300],'long_run_expected_completed_branch_updates':[101,201,301],
            'qualified_coefficients':None,'aerodynamic_validated':False,'actual_design_eligible':False,
            'limits':'Three-update serial I/O replay and source-path evidence only. No split-restart trajectory assumption, physical time, full-run invariance guarantee or aerodynamic qualification.'}
    (root/'analysis.json').write_text(json.dumps(report,indent=2)+'\n'); return report


def campaign(destination):
    root=Path(destination); root.mkdir(parents=True,exist_ok=False)
    (root/'.gitignore').write_text('/mesh.su2\n/control/mesh.su2\n/numbered/mesh.su2\n')
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY: raise ValueError('Executable differs')
    previous=json.loads((SOURCE.parent/'analysis.json').read_text()); batch=json.loads((SOURCE/'run.json').read_text())
    if binary_hash(SOURCE/'restart_flow.dat')!=previous['restart']['sha256'] or any(previous['linear_target_misses'].values()): raise ValueError('Source checkpoint/targets differ')
    sources=[]
    for name,path,ranges in [('CConfig.cpp','Common/src/CConfig.cpp',[(1273,1278),(9028,9033)]),('COutput.cpp','SU2_CFD/src/output/COutput.cpp',[(450,467),(630,648),(803,822),(2169,2176)])]:
        data=(CACHE/name).read_bytes(); lines=data.decode().splitlines()
        sources.append({'url':'https://raw.githubusercontent.com/su2code/SU2/v8.6.0/'+path,'sha256':binary_hash(CACHE/name),
                        'excerpts':[{'first_line':a,'last_line':b,'text':'\n'.join(lines[a-1:b])} for a,b in ranges]})
    (root/'source_audit.json').write_text(json.dumps(sources,indent=2)+'\n')
    spec={'source':str(SOURCE),'source_sha256':{name:binary_hash(SOURCE/name) for name in PROTECTED},'source_completed_updates':1008,
          'source_audit_sha256':binary_hash(root/'source_audit.json'),'executable_sha256':EXPECTED_BINARY,
          'mesh_sha256':batch['input_sha256']['mesh.su2'],'updates_each':3,'threads':1,'timeout_seconds_each':300,
          'hypothesis':'Numbered native/wall snapshots preserve a matched serial trajectory and avoid segmenting the next continuous trial.',
          'acceptance':'Exact numeric histories, native endpoint fields and parsed endpoint wall fields; last numbered copies equal base; all inner targets met. Predicted zero-based file indices1/2 for three updates at frequency1.'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    mesh=root/'mesh.su2'; mesh.write_bytes(gzip.decompress((SOURCE/'mesh.su2.gz').read_bytes()))
    if binary_hash(mesh)!=spec['mesh_sha256']: raise ValueError('Mesh differs')
    for label in ['control','numbered']:
        text=(SOURCE/'case.cfg').read_text()
        if label=='numbered':
            text,count=re.subn(r'^OUTPUT_WRT_FREQ\s*=.*$','OUTPUT_WRT_FREQ= 1',text,flags=re.MULTILINE)
            if count!=1: raise ValueError('Output frequency missing/duplicated')
            text+='\nWRT_RESTART_OVERWRITE= NO\nWRT_SURFACE_OVERWRITE= NO\n'
        config=root/(label+'_input.cfg'); config.write_text(text)
        print('Running matched three-update '+label+' output policy',flush=True)
        run(EXECUTABLE,config,mesh,root/label,iterations=3,timeout_s=300,threads=1,restart_source=SOURCE/'restart_flow.dat',iteration_offset=1008,history_fields=HISTORY)
        shutil.copyfile(SOURCE/'mesh.su2.gz',root/label/'mesh.su2.gz')
    print(json.dumps(compare(root),indent=2))


if __name__=='__main__':
    import sys
    campaign(sys.argv[1])
