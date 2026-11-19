"""Saved-history alternation and geometry-only hotspot-stencil diagnostics."""
import json
from pathlib import Path
import numpy as np
from aero.e387_boundary_mesh import read_su2
from aero.e387_cfl200_residuals import protected
from aero.e387_hotspot_transport_audit import edges_from_cells
from aero.su2_backend import binary_hash,read_history
from aero.su2_residual_hotspots import quad_quality

EXPORT=Path('output/e387_cfl200_residuals/20261119/end602')
LONG=Path('output/e387_high_cfl_long/20261119/continuous301/run/history.csv')
SHORT=Path('output/e387_scalar_limiter/20261119/matched10/none/history.csv')
KEYS=['rms[Rho]','CL','CD','CMz','rms[LM_1]','rms[LM_2]']


def alternation(values):
    """OLS linear trend plus an orthogonalized (-1)^n term; descriptive only."""
    y=np.asarray(values,float)
    if y.ndim!=1 or len(y)<6 or not np.all(np.isfinite(y)):raise ValueError('Six finite scalar samples required')
    n=np.arange(len(y));x=np.column_stack([np.ones(len(y)),n]);coef=np.linalg.lstsq(x,y,rcond=None)[0]
    e=y-x@coef;raw=(-1.)**n;z=raw-x@np.linalg.lstsq(x,raw,rcond=None)[0]
    amplitude=float(z@e/(z@z));sse=float(e@e);total=float(np.sum((y-y.mean())**2))
    explained=float(amplitude**2*(z@z));valid=sse>1e-24*max(float(y@y),1)
    return {'samples':len(y),'linear_slope_per_update':float(coef[1]),'range':float(np.ptp(y)),
        'signed_alternating_amplitude':amplitude,'alternating_peak_to_peak':2*abs(amplitude),
        'alternating_share_after_linear_detrend':explained/sse if valid else None,
        'alternating_share_total_variation':explained/total if total>1e-24 else None,
        'detrended_lag_one_correlation':float(np.corrcoef(e[:-1],e[1:])[0,1]) if valid else None}


def stencil_geometry(mesh,cells,edges,node):
    a,b=edges.T;local=edges[(a==node)|(b==node)]
    neighbors=np.unique(local);neighbors=neighbors[neighbors!=node]
    delta=mesh[neighbors]-mesh[node];length=np.linalg.norm(delta,axis=1);u=delta/length[:,None]
    # Directional coverage only: not the runtime WLS matrix or a truncation-error estimate.
    gram=u.T@u;quality=[];ratios=[];areas=[];incident=[]
    for ids in cells:
        if node not in ids:continue
        q=mesh[ids];v,w=quad_quality(mesh,np.array([ids]));quality.append(float(v[0]));ratios.append(float(w[0]))
        incident.append(set(ids))
        areas.append(float(.5*abs(np.sum(q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1)))))
    face_ratios=[max(areas[i],areas[j])/min(areas[i],areas[j]) for i in range(len(areas))
                 for j in range(i) if len(incident[i]&incident[j])==2]
    return {'mesh_node':node,'xy':mesh[node].tolist(),'neighbors':len(neighbors),'incident_cells':len(areas),
        'minimum_scaled_corner':min(quality),'maximum_cell_edge_ratio':max(ratios),
        'edge_length_range':[float(length.min()),float(length.max())],
        'incident_cell_area_range':[min(areas),max(areas)],'incident_cell_max_to_min_area':max(areas)/min(areas),
        'max_edge_adjacent_cell_area_ratio':max(face_ratios) if face_ratios else None,
        'direction_gram_eigenvalues':np.linalg.eigvalsh(gram).tolist(),
        'direction_gram_condition':float(np.linalg.cond(gram))}


def analyze(destination):
    prior=json.loads((EXPORT/'analysis.json').read_text());spec=json.loads((EXPORT/'experiment.json').read_text())
    if not prior['localization_verified']:raise ValueError('Verified residual localization required')
    protected(EXPORT)
    mesh_path=EXPORT/'probe/mesh.su2'
    if binary_hash(mesh_path)!=spec['mesh_sha256']:raise ValueError('Mesh differs')
    inputs={str(p):binary_hash(p) for p in [LONG,SHORT,EXPORT/'analysis.json',EXPORT/'experiment.json',mesh_path]}
    long=read_history(LONG);short=read_history(SHORT)
    if len(long)!=301 or len(short)!=10:raise ValueError('Pinned history lengths differ')
    if [v['Inner_Iter'] for v in long]!=list(range(301)) or [v['Inner_Iter'] for v in short]!=list(range(10)):raise ValueError('History sequence differs')
    windows={'continuous_first10':long[:10],'continuous_last10':long[-10:],
             'continuous_last50':long[-50:],'continuous_last100':long[-100:],
             'restart_next10':short}
    temporal={label:{key:alternation([v[key] for v in rows]) for key in KEYS} for label,rows in windows.items()}
    mesh,cells,_=read_su2(mesh_path);edges=edges_from_cells(cells)
    nodes=[p['mesh_node'] for p in prior['residuals']['Residual_Density']['top_raw_points']]
    geometry=[stencil_geometry(mesh,cells,edges,i) for i in nodes]
    result={'input_sha256':inputs,'window_definitions':{'continuous_first10':'lineage302-311',
        'continuous_last10':'lineage593-602','continuous_last50':'lineage553-602',
        'continuous_last100':'lineage503-602','restart_next10':'separate native602 restart, lineage603-612'},
        'method':'OLS y=a+b*n+c*(-1)^n using alternating regressor orthogonalized against [1,n]. Shares compare added alternating explained sum of squares to linear-detrended SSE and to mean-centered total SS. Lag1 applies to linear-detrended values.',
        'temporal':temporal,'density_hotspot_stencils':geometry,
        'input_preserved':{p:binary_hash(p)==sha for p,sha in inputs.items()},
        'root_cause_established':False,'spatial_time_series_available':False,'physical_frequency_identified':False,
        'qualified_coefficients':None,'aerodynamic_validated':False,
        'limits':'Fixed exploratory windows, not convergence gates or statistical significance tests. Linear detrending does not remove nonlinear slow drift. Ten-node geometry is not mesh independence or the actual SU2 gradient operator. A single residual map cannot establish temporal oscillation at a node. Pseudo-iterations are not physical time.'}
    if not all(result['input_preserved'].values()):raise ValueError('Source changed')
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    (root/'analysis.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'continuous_tail_density':temporal['continuous_last10']['rms[Rho]'],
        'continuous100_density':temporal['continuous_last100']['rms[Rho]'],'peak_stencil':geometry[0]},indent=2))
    return result


if __name__=='__main__':
    import sys
    analyze(sys.argv[1])
