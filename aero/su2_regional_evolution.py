"""Track regional residual/state changes across exactly 100 fixed-step updates."""
import gzip
import json
from pathlib import Path
import numpy as np
from aero.su2_backend import binary_hash,read_history,run
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE,EXPECTED_BINARY
from aero.su2_residual_hotspots import campaign as export_probe,SOURCE
from aero.su2_wall_probe import read_surface

BASE=Path('output/su2_linear_effort/20261115/residual_hotspots')


def read_export(root):
    root=Path(root);vtk=root/'probe/flow.vtk'
    manifest=json.loads((root/'export_manifest.json').read_text())
    if binary_hash(vtk.with_suffix('.vtk.gz'))!=manifest['compressed_sha256']:
        raise ValueError('Compressed probe identity differs')
    if not vtk.exists():vtk.write_bytes(gzip.decompress(vtk.with_suffix('.vtk.gz').read_bytes()))
    if binary_hash(vtk)!=manifest['vtk_sha256']:raise ValueError('Raw probe identity differs')
    return read_surface(vtk)


def regional_comparison(points,initial,final):
    masks={'near_airfoil':(points[:,0]>-.2)&(points[:,0]<1.2)&(points[:,1]>-.25)&(points[:,1]<.25),
           'downstream':points[:,0]>1.2,'full_domain':np.ones(len(points),dtype=bool)}
    result={}
    for name,mask in masks.items():
        if not mask.any():raise ValueError('Empty diagnostic region')
        region={'point_count':int(sum(mask)),'residual_rms':{},'state_relative_l2_change':{}}
        for key in ['Residual_Density','Residual_LM_intermittency','Residual_LM_RE_THETA_T']:
            a=float(np.sqrt(np.mean(initial[key][mask]**2)));b=float(np.sqrt(np.mean(final[key][mask]**2)))
            region['residual_rms'][key]={'initial':a,'final':b,'final_over_initial':b/a if a else None}
        for key in ['Density','LM_gamma','LM_Re_t']:
            a,b=initial[key][mask],final[key][mask]
            region['state_relative_l2_change'][key]=float(np.linalg.norm(b-a)/max(np.linalg.norm(a),1e-30))
        result[name]=region
    centers={}
    for key in ['Residual_LM_intermittency','Residual_LM_RE_THETA_T']:
        centers[key]={}
        for label,fields in [('initial',initial),('final',final)]:
            energy=fields[key]**2
            centers[key][label]=(np.sum(points[:,:2]*energy[:,None],axis=0)/sum(energy)).tolist()
    return {'regions':result,'squared_residual_centroids_xy':centers,
            'normalization':'Unweighted RMS within each fixed region; state changes relative to initial regional L2 norm'}


def campaign(destination):
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable differs')
    digest=binary_hash(SOURCE/'restart_flow.dat')
    spec={'source':str(SOURCE),'checkpoint_sha256':digest,
          'baseline_probe':str(BASE),'main_updates':100,'probe_updates_each':1,
          'baseline_manifest_sha256':binary_hash(BASE/'export_manifest.json'),
          'comparison_separation_updates':100,'fixed_cfl':25.393,'linear_cap':20,'threads':1,
          'hypothesis':'The dominant downstream scalar residual may reflect evolving transport rather than a local mesh defect',
          'limits':'One finite interval; regional metrics do not replace the global release screen or prove physical unsteadiness'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    print('Running 100 fixed-step updates for regional evolution',flush=True)
    result=run(EXECUTABLE,SOURCE/'case.cfg',SOURCE/'ogrid_e387.su2',root/'interval',
               iterations=100,threads=1,timeout_s=360,restart_source=SOURCE/'restart_flow.dat',
               iteration_offset=5406,history_fields=HISTORY)
    if result['status']!='batch_completed' or result['history_rows']!=100:
        raise RuntimeError('Regional interval incomplete')
    export_probe(root/'endpoint',source=root/'interval',iteration_offset=5506)
    points,initial=read_export(BASE);other,final=read_export(root/'endpoint')
    if not np.array_equal(points,other):raise ValueError('Probe coordinates differ')
    report=regional_comparison(points,initial,final)
    a=read_history(BASE/'probe/history.csv')[0];b=read_history(root/'endpoint/probe/history.csv')[0]
    report['force_changes']={k:{'initial':a[k],'final':b[k],
                                'relative_change':(b[k]-a[k])/max(abs(a[k]),1e-3)}
                             for k in ['CL','CD','CMz']}
    report.update({'source_preserved':binary_hash(SOURCE/'restart_flow.dat')==digest,
                   'aerodynamic_validated':False,'actual_design_eligible':False,
                   'qualified_coefficients':None})
    (root/'comparison.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2),flush=True)


if __name__=='__main__':
    import sys
    campaign(sys.argv[1])
