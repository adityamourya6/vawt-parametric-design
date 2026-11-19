"""Isolated one-update export from the protected CFL200 lineage602 endpoint."""
import gzip
import json
from pathlib import Path
import re
import shutil
import numpy as np
from scipy.spatial import cKDTree
from aero.e387_boundary_mesh import read_su2,boundary_loop
from aero.e387_endpoint_residuals import archive_source
from aero.e387_hybrid_residuals import RESIDUALS,residual_summary,node_metrics
from aero.e387_late_state_regions import regions,WEIGHTS
from aero.e387_residual_scaling import norms
from aero.e387_preconditioned_long import history_guard
from aero.su2_backend import binary_hash,read_history,run
from aero.su2_continuation_report import options
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE,EXPECTED_BINARY
from aero.su2_wall_probe import read_surface

SOURCE=Path('output/e387_high_cfl_long/20261119/continuous301/run')


def configuration(text):
    for key,value in [('ITER','1'),('OUTPUT_FILES','(PARAVIEW_ASCII, SURFACE_PARAVIEW_ASCII)')]:
        text,n=re.subn(r'^'+key+r'\s*=.*$',key+'= '+value,text,flags=re.M)
        if n!=1:raise ValueError('Missing/duplicate '+key)
    return text


def prepare(destination):
    source=json.loads((SOURCE.parent/'analysis.json').read_text())
    if not source['full_budget_completed'] or not source['limited_numerical_checks_passed']:
        raise ValueError('Complete integrity-verified source required, not physical qualification')
    if binary_hash(SOURCE/'restart_flow.dat')!=source['snapshots'][-1]['restart']['sha256']:raise ValueError('Source endpoint changed')
    weights=json.loads((WEIGHTS/'analysis.json').read_text());mesh_sha=json.loads((SOURCE/'run.json').read_text())['input_sha256']['mesh.su2']
    if mesh_sha!=weights['mesh_sha256'] or binary_hash(WEIGHTS/'native_dual_areas.npy')!=weights['native_dual_areas_sha256']:
        raise ValueError('Mesh/area provenance differs')
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable changed')
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    (root/'.gitignore').write_text('mesh.su2\nflow*.vtk\n')
    names=['case.cfg','history.csv','restart_flow.dat','surface_flow.vtk','run.json','mesh.su2.gz']
    spec={'source':str(SOURCE),'source_lineage':602,'isolated_extra_updates':1,
          'source_sha256':{n:binary_hash(SOURCE/n) for n in names},'source_analysis_sha256':binary_hash(SOURCE.parent/'analysis.json'),
          'mesh_sha256':mesh_sha,'weights_sha256':weights['native_dual_areas_sha256'],
          'executable_sha256':EXPECTED_BINARY,'threads':1,'timeout_s':300,
          'purpose':'Export density/intermittency/transition-Re stored algebraic residuals; reconcile raw point RMS to the same diagnostic update history before regional interpretation.',
          'acceptance':'One finite completed probe update, zero inner-target misses, unchanged source/settings exceptITER/output request, exact native input, finite scalar residuals and one-to-one planar mesh mapping. All three exported log10 point RMS values must match own history within1e-6.',
          'regions':{'near_airfoil':'-.2<x<1.2 and abs(y)<.25','upstream':'x<-.2','downstream':'x>1.2','other':'complement; partition all nodes'},
          'normalizations':{'monitored_raw':'sqrt(sum(R_i^2)/N); regional shares sum(R_i^2 in region)/sum(R_i^2)',
                            'per_area_point':'sqrt(sum((R_i/A_i)^2)/N), diagnostic only',
                            'per_area_area_weighted':'sqrt(sum(R_i^2/A_i)/sum(A_i)), diagnostic only'},
          'limits':'One extra update from an isolated input copy (lineage603). Stored residual and solution fields can reflect different stages. No requirement to match source final pre-update history; no gate replacement, physical error estimate, root cause or coefficient release.'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    (root/'input.cfg').write_text(configuration((SOURCE/'case.cfg').read_text()))
    mesh=root/'mesh.su2';mesh.write_bytes(gzip.decompress((SOURCE/'mesh.su2.gz').read_bytes()))
    if binary_hash(mesh)!=mesh_sha:raise ValueError('Actual mesh differs')
    archive_source(root/'source_audit.json')


def protected(destination):
    spec=json.loads((Path(destination)/'experiment.json').read_text())
    checks={n:binary_hash(SOURCE/n)==sha for n,sha in spec['source_sha256'].items()}
    checks['source_analysis']=binary_hash(SOURCE.parent/'analysis.json')==spec['source_analysis_sha256']
    if not all(checks.values()):raise ValueError('Protected source changed')
    return checks


def export(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text());protected(root)
    if binary_hash(EXECUTABLE)!=spec['executable_sha256'] or binary_hash(root/'mesh.su2')!=spec['mesh_sha256']:raise ValueError('Executable/mesh changed')
    if (root/'input.cfg').read_text()!=configuration((SOURCE/'case.cfg').read_text()):raise ValueError('Prepared settings changed')
    result=run(EXECUTABLE,root/'input.cfg',root/'mesh.su2',root/'probe',iterations=1,threads=1,timeout_s=300,
               restart_source=SOURCE/'restart_flow.dat',iteration_offset=602,history_fields=HISTORY,stop_condition=history_guard)
    shutil.copyfile(SOURCE/'mesh.su2.gz',root/'probe/mesh.su2.gz')
    print(json.dumps({'status':result['status'],'history_rows':result['history_rows']},indent=2),flush=True)
    if result['status']!='batch_completed' or result['history_rows']!=1:raise ValueError('Export failed; preserve probe evidence')
    before,after=options(SOURCE/'case.cfg'),options(root/'probe/case.cfg')
    if {k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}!={'ITER','OUTPUT_FILES'}:raise ValueError('Unexpected diagnostic settings')
    if binary_hash(root/'probe/restart_input.dat')!=spec['source_sha256']['restart_flow.dat']:raise ValueError('Native copy differs')
    volume=root/'probe/flow.vtk';packed=root/'probe/flow.vtk.gz'
    packed.write_bytes(gzip.compress(volume.read_bytes(),mtime=0))
    manifest={'volume_sha256':binary_hash(volume),'compressed_volume_sha256':binary_hash(packed),
              'surface_sha256':binary_hash(root/'probe/surface_flow.vtk'),'compressed_mesh_sha256':binary_hash(root/'probe/mesh.su2.gz'),
              'protected':protected(root)}
    (root/'exports.json').write_text(json.dumps(manifest,indent=2)+'\n')


def analyze(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text());manifest=json.loads((root/'exports.json').read_text());protected(root)
    probe=root/'probe';packed=probe/'flow.vtk.gz';volume=probe/'flow.vtk'
    if binary_hash(packed)!=manifest['compressed_volume_sha256']:raise ValueError('Packed volume changed')
    if not volume.exists():volume.write_bytes(gzip.decompress(packed.read_bytes()))
    if binary_hash(volume)!=manifest['volume_sha256']:raise ValueError('Volume changed')
    if binary_hash(probe/'mesh.su2.gz')!=manifest['compressed_mesh_sha256']:raise ValueError('Packed mesh changed')
    mesh_path=root/'mesh.su2'
    if not mesh_path.exists():mesh_path.write_bytes(gzip.decompress((probe/'mesh.su2.gz').read_bytes()))
    if binary_hash(mesh_path)!=spec['mesh_sha256'] or binary_hash(WEIGHTS/'native_dual_areas.npy')!=spec['weights_sha256']:raise ValueError('Mesh/weights changed')
    points,fields=read_surface(volume);mesh,cells,markers=read_su2(mesh_path)
    if not np.all(np.isfinite(points)) or np.max(abs(points[:,2]))>1e-12:raise ValueError('Expected finite planar points')
    distance,mapping=cKDTree(mesh).query(points[:,:2])
    if len(points)!=len(mesh) or len(np.unique(mapping))!=len(mesh) or distance.max()>1e-5:raise ValueError('Volume/mesh mapping differs')
    area=np.load(WEIGHTS/'native_dual_areas.npy',allow_pickle=False)[mapping];masks=regions(points[:,:2])
    quality,aspect,_,_=node_metrics(mesh,cells)
    wall_distance=cKDTree(mesh[np.unique(markers['Airfoil'])]).query(points[:,:2])[0]
    rows=read_history(probe/'history.csv')
    if len(rows)!=1:raise ValueError('Expected one diagnostic update')
    row=rows[0];misses={k:int(row[k]>-6) for k in ['LinSolRes','LinSolResTurb','LinSolResTrans']}
    data={};arrays={'xy':points[:,:2],'area':area,'wall_xy':boundary_loop(mesh,markers['Airfoil'])}
    x,y=points[:,:2].T
    exploratory={'trailing_edge_box':(x>.95)&(x<1.05)&(abs(y)<.05),
                 'leading_edge_box':(abs(x)<.05)&(abs(y)<.05),
                 'downstream_corridor':(x>1.2)&(abs(y)<1),
                 'downstream_outside_corridor':(x>1.2)&(abs(y)>=1)}
    for field,history in RESIDUALS:
        values=fields[field];matched=True;error=None
        try:raw=residual_summary(values,row[history],masks)
        except ValueError as exc:
            matched=False;error=str(exc);raw={'history_log10_rms':row[history]}
        if matched:
            alternate=norms(values,area,masks);order=np.argsort(abs(values))[-10:][::-1]
            top=[{'xy':points[i,:2].tolist(),'mesh_node':int(mapping[i]),'signed_residual':float(values[i]),
                  'nearest_wall_node_distance':float(wall_distance[i]),'incident_min_scaled_corner':float(quality[mapping[i]]),
                  'incident_max_edge_ratio':float(aspect[mapping[i]])} for i in order]
        else:alternate=None;top=[]
        extra=None
        if matched:
            energy=values**2;total=float(energy.sum())
            extra={'squared_residual_shares':{k:float(energy[m].sum()/total) for k,m in exploratory.items()},
                   'top_ten_node_squared_residual_share':float(np.sort(energy)[-10:].sum()/total)}
        data[field]={'raw_history_match':matched,'normalization_error':error,'raw':raw,'alternative_norms':alternate,'top_raw_points':top,
                     'exploratory_drilldown':extra}
        arrays[field]=values
    for name,mask in masks.items():arrays['mask_'+name]=mask
    np.savez_compressed(root/'residual_fields.npz',**arrays)
    matches=all(v['raw_history_match'] for v in data.values())
    valid=bool(matches and not any(misses.values()))
    result={'source_lineage':602,'diagnostic_extra_updates':1,'probe_lineage':603,'points':len(points),
            'maximum_mesh_map_distance':float(distance.max()),'history':row,'inner_misses':misses,
            'region_counts':{k:int(v.sum()) for k,v in masks.items()},
            'region_area_fractions':{k:float(area[v].sum()/area.sum()) for k,v in masks.items()},
            'exploratory_drilldown_scope':{'status':'Post-export diagnostic drilldown, not a new acceptance gate; boxes/corridor follow existing historical hotspot definitions and may overlap.',
                'trailing_edge_box':'.95<x<1.05 and abs(y)<.05','leading_edge_box':'abs(x)<.05 and abs(y)<.05',
                'downstream_corridor':'x>1.2 and abs(y)<1','downstream_outside_corridor':'x>1.2 and abs(y)>=1'},
            'residuals':data,'all_raw_history_matches':matches,'localization_verified':valid,
            'diagnostic_arrays_sha256':binary_hash(root/'residual_fields.npz'),'protected':protected(root),
            'qualified_coefficients':None,'aerodynamic_validated':False,'actual_design_eligible':False,'root_cause_established':False,
            'limits':spec['limits']}
    (root/'analysis.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'localization_verified':valid,'region_counts':result['region_counts'],
        'residuals':{k:{'match':v['raw_history_match'],'raw':v['raw']} for k,v in data.items()}},indent=2))
    return result


if __name__=='__main__':
    import sys
    {'prepare':prepare,'export':export,'analyze':analyze}[sys.argv[1]](sys.argv[2])
