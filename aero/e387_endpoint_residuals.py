"""Isolated endpoint residual export, with explicit norm and stage limits."""
import gzip
import json
from pathlib import Path
import re
import shutil
import numpy as np
from scipy.spatial import cKDTree
from aero.e387_boundary_mesh import read_su2
from aero.e387_hybrid_residuals import RESIDUALS,residual_summary
from aero.e387_late_state_regions import regions,WEIGHTS
from aero.e387_residual_scaling import norms
from aero.e387_preconditioned_long import history_guard
from aero.su2_backend import binary_hash,read_history,run
from aero.su2_continuation_report import options
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE,EXPECTED_BINARY
from aero.su2_wall_probe import read_surface

SOURCE=Path('output/e387_warm_cfl_long/20261118/recovered301')


def archive_source(destination):
    import hashlib
    import urllib.request
    sources={
        'src/output/CFlowCompOutput.cpp':('4b8bc323df943d2aab441a561777ac3f8a8e57d994a6c17a91c9d68eb94c7b29',[(315,327),(360,373),(404,411)]),
        'src/output/CFlowOutput.cpp':('fc2c8f6915952e543a7f02b42bb757d1006762d896b2a488f6136ab05bd85411',[(1289,1298),(1701,1716)]),
        'include/solvers/CScalarSolver.inl':('828fb7f64ef58a14d0a0d21011787d082de2d3827a1bba06c753ec367079fb58',[(481,522),(525,567),(574,598)]),
        'include/solvers/CFVMFlowSolverBase.hpp':('496938310d2c746ad0e31222d23fd9478ab98ced6795f76c8c7ff85aa3f2d063',[(1003,1027)]),
        'include/solvers/CFVMFlowSolverBase.inl':('ef228099073057584c196405b674ff8dbf246a3fa325e636e36eff2a423c4e68',[(588,610),(617,641)]),
    }
    records=[]
    for relative,(expected,ranges) in sources.items():
        url='https://raw.githubusercontent.com/su2code/SU2/v8.6.0/SU2_CFD/'+relative
        raw=urllib.request.urlopen(url,timeout=60).read()
        if hashlib.sha256(raw).hexdigest()!=expected:raise ValueError('Tagged source differs')
        lines=raw.decode().splitlines()
        records.append({'url':url,'sha256':expected,'excerpts':[{'first_line':a,'last_line':b,'text':'\n'.join(lines[a-1:b])} for a,b in ranges]})
    report={'tagged_sources':records,'interpretation':'Output reads stored LinSysRes and current solution variables. Implicit preparation accumulates RMS from the RHS before linear solve and solution update. Do not assume all exported solution/primitive/residual fields share a single evaluation stage.',
            'limits':'Tagged-source trace plus observed RMS agreement, not independent binary-build equivalence or physical validation.'}
    Path(destination).write_text(json.dumps(report,indent=2)+'\n')


def configuration(text):
    text,n=re.subn(r'^OUTPUT_FILES\s*=.*$','OUTPUT_FILES= (PARAVIEW_ASCII, SURFACE_PARAVIEW_ASCII)',text,flags=re.M)
    if n!=1:raise ValueError('Missing/duplicate output setting')
    return text


def campaign(destination):
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    (root/'.gitignore').write_text('/mesh.su2\n/*/mesh.su2\n/*/flow.vtk\n/*/flow_*.vtk\n')
    previous=json.loads((SOURCE/'comparison.json').read_text());spec=json.loads((SOURCE/'experiment.json').read_text())
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable changed')
    protected={label:{name:binary_hash(SOURCE/label/name) for name in ['restart_flow.dat','case.cfg','history.csv','surface_flow.vtk','run.json']} for label in ['cfl2','cfl5']}
    mesh=root/'mesh.su2';mesh.write_bytes(gzip.decompress((SOURCE/'cfl2/mesh.su2.gz').read_bytes()))
    if binary_hash(mesh)!=spec['mesh_sha256']:raise ValueError('Mesh changed')
    declaration={'source':str(SOURCE),'source_comparison_sha256':binary_hash(SOURCE/'comparison.json'),
                 'source_sha256':protected,'source_lineage':1710,'probe_extra_updates':1,
                 'executable_sha256':EXPECTED_BINARY,'mesh_sha256':spec['mesh_sha256'],
                 'purpose':'Export pointwise density/transition residuals; verify raw RMS against same probe history before localization.',
                 'limits':'Each isolated probe performs one extra update. Solution and residual storage stages must not be assumed identical. No source modification or aerodynamic release.'}
    (root/'experiment.json').write_text(json.dumps(declaration,indent=2)+'\n')
    results={}
    for label in ['cfl2','cfl5']:
        source=SOURCE/label
        if not previous['cases'][label]['full_budget_completed'] or protected[label]['restart_flow.dat']!=previous['cases'][label]['snapshots'][-1]['restart']['sha256']:raise ValueError('Endpoint identity differs')
        config=root/(label+'_input.cfg');config.write_text(configuration((source/'case.cfg').read_text()))
        print('Exporting one diagnostic update: '+label,flush=True)
        result=run(EXECUTABLE,config,mesh,root/label,iterations=1,threads=1,timeout_s=240,
                   restart_source=source/'restart_flow.dat',iteration_offset=1710,history_fields=HISTORY,stop_condition=history_guard)
        shutil.copyfile(source/'mesh.su2.gz',root/label/'mesh.su2.gz')
        if result['status']!='batch_completed' or result['history_rows']!=1:raise ValueError('Diagnostic export failed; retain evidence')
        before,after=options(source/'case.cfg'),options(root/label/'case.cfg')
        changed={k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}
        if changed!={'ITER','OUTPUT_FILES'}:raise ValueError('Unexpected diagnostic option changes')
        if binary_hash(root/label/'restart_input.dat')!=protected[label]['restart_flow.dat']:raise ValueError('Probe initial state differs')
        volume=root/label/'flow.vtk';packed=volume.with_suffix('.vtk.gz')
        packed.write_bytes(gzip.compress(volume.read_bytes(),mtime=0))
        results[label]={'volume_sha256':binary_hash(volume),'compressed_volume_sha256':binary_hash(packed),
                        'surface_sha256':binary_hash(root/label/'surface_flow.vtk'),'changed_options':sorted(changed)}
    preserved={label:{name:binary_hash(SOURCE/label/name)==sha for name,sha in files.items()} for label,files in protected.items()}
    if not all(all(files.values()) for files in preserved.values()):raise ValueError('Source modified')
    (root/'exports.json').write_text(json.dumps({'cases':results,'source_preserved':preserved},indent=2)+'\n')
    analyze(root)


def analyze(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text());exports=json.loads((root/'exports.json').read_text())
    scale=json.loads((WEIGHTS/'analysis.json').read_text());weight_file=WEIGHTS/'native_dual_areas.npy'
    if binary_hash(weight_file)!=scale['native_dual_areas_sha256'] or spec['mesh_sha256']!=scale['mesh_sha256']:raise ValueError('Area/mesh identity differs')
    import hashlib
    mesh_file=root/'cfl2/mesh.su2'
    raw=mesh_file.read_bytes() if mesh_file.exists() else gzip.decompress(mesh_file.with_suffix('.su2.gz').read_bytes())
    if hashlib.sha256(raw).hexdigest()!=spec['mesh_sha256']:raise ValueError('Actual mesh differs')
    if binary_hash(SOURCE/'comparison.json')!=spec['source_comparison_sha256']:raise ValueError('Source comparison changed')
    preserved={label:{name:binary_hash(SOURCE/label/name)==sha for name,sha in files.items()} for label,files in spec['source_sha256'].items()}
    if not all(all(files.values()) for files in preserved.values()):raise ValueError('Protected sources changed')
    area_mesh=np.load(weight_file,allow_pickle=False);mesh,_,markers=read_su2(mesh_file)
    cases={}
    for label,export in exports['cases'].items():
        folder=root/label;packed=folder/'flow.vtk.gz';volume=folder/'flow.vtk'
        if binary_hash(packed)!=export['compressed_volume_sha256']:raise ValueError('Volume archive changed')
        if not volume.exists():volume.write_bytes(gzip.decompress(packed.read_bytes()))
        if binary_hash(volume)!=export['volume_sha256']:raise ValueError('Volume changed')
        points,fields=read_surface(volume)
        if not np.all(np.isfinite(points)) or np.max(abs(points[:,2]))>1e-12:raise ValueError('Expected finite planar coordinates')
        distance,mapping=cKDTree(mesh).query(points[:,:2])
        if len(points)!=len(mesh) or len(np.unique(mapping))!=len(mesh) or distance.max()>1e-5:raise ValueError('Volume/mesh mapping differs')
        masks=regions(points[:,:2]);area=area_mesh[mapping]
        wall_dist=cKDTree(mesh[np.unique(markers['Airfoil'])]).query(points[:,:2])[0]
        row=read_history(folder/'history.csv')[0];residuals={}
        for field,history in RESIDUALS:
            values=fields[field]
            try:raw=residual_summary(values,row[history],masks);matched=True;error=None
            except ValueError as exc:
                raw={'export_log10_rms':float(np.log10(np.sqrt(np.mean(values**2)))),'history_log10_rms':row[history]};matched=False;error=str(exc)
            alternatives=norms(values,area,masks);largest=np.argsort(abs(values))[-10:][::-1]
            residuals[field]={'raw_history_match':matched,'normalization_error':error,'raw':raw,'alternative_norms':alternatives,
                'top_raw_points':[{'xy':points[i,:2].tolist(),'mesh_node':int(mapping[i]),'residual':float(values[i]),'nearest_wall_node_distance':float(wall_dist[i])} for i in largest]}
        cases[label]={'points':len(points),'maximum_map_distance':float(distance.max()),'residuals':residuals,
                      'history':row,'region_counts':{name:int(mask.sum()) for name,mask in masks.items()}}
    report={'cases':cases,'source_preserved':exports['source_preserved'],'weights_sha256':binary_hash(weight_file),
            'all_raw_history_matches':all(v['raw_history_match'] for case in cases.values() for v in case['residuals'].values()),
            'qualified_coefficients':None,'aerodynamic_validated':False,'actual_design_eligible':False,
            'limits':'One isolated diagnostic update per endpoint. Raw residual localization is conditional on same-probe RMS match. Alternative area norms have no release thresholds. Regions partition nodes; area is assigned, not clipped. This does not establish storage-stage equivalence with solution fields, root cause or physical error.'}
    (root/'analysis.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'all_raw_history_matches':report['all_raw_history_matches'],'cases':{label:{field:{'match':v['raw_history_match'],'raw':v['raw']} for field,v in case['residuals'].items()} for label,case in cases.items()}},indent=2))
    return report


if __name__=='__main__':
    import sys
    campaign(sys.argv[1])
