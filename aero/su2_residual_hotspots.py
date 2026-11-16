"""Isolated algebraic residual export and geometric mesh diagnostics."""
import gzip
import json
import re
from pathlib import Path
import numpy as np

from aero.su2_backend import binary_hash, read_history, run
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE, EXPECTED_BINARY
from aero.su2_wall_probe import read_surface

SOURCE=Path('output/su2_linear_effort/20261115/gradient_wls/wls')


def read_mesh(path):
    lines=Path(path).read_text().splitlines()
    i=next(i for i,s in enumerate(lines) if s.startswith('NELEM='))
    n=int(lines[i].split('=')[1]); raw=[list(map(int,s.split())) for s in lines[i+1:i+1+n]]
    if any(s[0]!=9 for s in raw):raise ValueError('This audit requires all-quadrilateral 2D mesh')
    quads=np.array([s[1:5] for s in raw],dtype=int)
    i=next(i for i,s in enumerate(lines) if s.startswith('NPOIN='))
    n=int(lines[i].split('=')[1]);points=np.empty((n,2));seen=set()
    for s in lines[i+1:i+1+n]:
        x,y,node=s.split();node=int(node)
        if node in seen or not 0<=node<n:raise ValueError('Invalid node identity')
        seen.add(node);points[node]=[float(x),float(y)]
    if len(seen)!=n:raise ValueError('Missing node')
    markers={}
    for i,s in enumerate(lines):
        if s.startswith('MARKER_TAG='):
            name=s.split('=')[1].strip();count=int(lines[i+1].split('=')[1])
            edges=np.array([list(map(int,t.split()[1:3])) for t in lines[i+2:i+2+count]])
            markers[name]=edges
    return points,quads,markers


def quad_quality(points,quads):
    q=np.asarray(points)[np.asarray(quads)]
    forward=np.roll(q,-1,axis=1)-q
    backward=np.roll(q,1,axis=1)-q
    cross=forward[:,:,0]*backward[:,:,1]-forward[:,:,1]*backward[:,:,0]
    # The tutorial connectivity is consistently clockwise. Normalize winding;
    # a negative raw corner determinant alone is not an inverted-cell verdict.
    area2=np.sum(q[:,:,0]*np.roll(q[:,:,1],-1,axis=1)-q[:,:,1]*np.roll(q[:,:,0],-1,axis=1),axis=1)
    cross=cross*np.sign(area2)[:,None]
    lengths=np.linalg.norm(forward,axis=2)
    denominator=lengths*np.linalg.norm(backward,axis=2)
    scaled=np.divide(cross,denominator,out=np.zeros_like(cross),where=denominator>0)
    ratio=np.divide(lengths.max(axis=1),lengths.min(axis=1),
                    out=np.full(len(q),np.inf),where=lengths.min(axis=1)>0)
    return scaled.min(axis=1),ratio


def analyze(folder):
    root=Path(folder);probe=root/'probe'
    compressed=probe/'flow.vtk.gz'
    vtk=probe/'flow.vtk'
    if not vtk.exists():
        vtk.write_bytes(gzip.decompress(compressed.read_bytes()))
    points,fields=read_surface(vtk)
    if not np.all(np.isfinite(points)) or np.max(np.abs(points[:,2]))>1e-12:
        raise ValueError('Expected finite planar output coordinates')
    mesh_points,quads,markers=read_mesh(probe/'ogrid_e387.su2')
    scaled,aspect=quad_quality(mesh_points,quads)
    wall=mesh_points[np.unique(markers['Airfoil'])]
    history=read_history(probe/'history.csv')
    if len(history)!=1:raise ValueError('Expected exactly one diagnostic update')
    stats={'mesh_nodes':len(mesh_points),'mesh_quads':len(quads),
           'minimum_scaled_corner_jacobian':float(scaled.min()),
           'nonpositive_scaled_corner_cells':int(sum(scaled<=0)),
           'maximum_edge_length_ratio':float(aspect.max()),
           'edge_length_ratio_percentiles':dict(zip(['50','95','99'],map(float,np.percentile(aspect,[50,95,99])))),
           'field_names':list(fields),'residual_fields':{},
           'near_airfoil_box':{'x':[-.2,1.2],'y':[-.25,.25]},
           'downstream_halfspace':{'x_greater_than':1.2},
           'downstream_corridor':{'x_greater_than':1.2,'absolute_y_less_than':1.0},
           'share_definition':'sum(residual^2 in region) / sum(residual^2 on all exported points), unweighted',
           'scope':'Geometric corner/edge screens and pointwise LinSysRes export only; no CFD mesh-independence acceptance',
           'aerodynamic_validated':False,'cfd_mesh_accepted':False}
    q=mesh_points[quads]
    area2=np.sum(q[:,:,0]*np.roll(q[:,:,1],-1,axis=1)-q[:,:,1]*np.roll(q[:,:,0],-1,axis=1),axis=1)
    stats['input_clockwise_cells']=int(sum(area2<0))
    stats['input_counterclockwise_cells']=int(sum(area2>0))
    stats['input_zero_signed_area_cells']=int(sum(area2==0))
    stats['corner_metric_convention']='Winding-normalized corner cross/(adjacent edge lengths); convex CW and CCW are positive'
    for key,history_key in [('Residual_Density','rms[Rho]'),
                            ('Residual_LM_intermittency','rms[LM_1]'),
                            ('Residual_LM_RE_THETA_T','rms[LM_2]')]:
        if key not in fields:raise ValueError(f'Missing requested residual field: {key}')
        values=fields[key]
        if values.ndim!=1:raise ValueError('Expected scalar residual')
        mag=np.abs(values);order=np.argsort(mag)[::-1];energy=values**2;total=float(energy.sum())
        if not np.isfinite(total):raise ValueError('Nonfinite squared-residual sum')
        top=[]
        for index in order[:10]:
            xy=points[index,:2];node=int(np.argmin(np.sum((mesh_points-xy)**2,axis=1)))
            if np.linalg.norm(mesh_points[node]-xy)>1e-5:raise ValueError('Output coordinates do not match mesh')
            incident=np.any(quads==node,axis=1)
            top.append({'output_point_index':int(index),'mesh_node':node,'xy':xy.tolist(),
                        'signed_residual':float(values[index]),
                        'nearest_wall_node_distance':float(np.sqrt(np.min(np.sum((wall-xy)**2,axis=1)))),
                        'incident_cell_min_scaled_corner_jacobian':float(scaled[incident].min()),
                        'incident_cell_max_edge_length_ratio':float(aspect[incident].max())})
        near=((points[:,0]>-.2)&(points[:,0]<1.2)&(points[:,1]>-.25)&(points[:,1]<.25))
        downstream=points[:,0]>1.2
        wake=downstream&(np.abs(points[:,1])<1.0)
        export_log_rms=float(np.log10(np.sqrt(np.mean(energy))))
        difference=export_log_rms-history[0][history_key]
        if abs(difference)>1e-6:raise ValueError('Export/history RMS mapping does not match this probe')
        stats['residual_fields'][key]={'max_absolute':float(mag.max()),
            'export_log10_rms':export_log_rms,'history_log10_rms':history[0][history_key],
            'export_minus_history_log10_rms':difference,
            'top_1_percent_squared_residual_share':float(energy[order[:max(1,int(.01*len(order)))]].sum()/total) if total else 0,
            'near_airfoil_box_squared_residual_share':float(energy[near].sum()/total) if total else 0,
            'downstream_x_gt_1p2_squared_residual_share':float(energy[downstream].sum()/total) if total else 0,
            'downstream_abs_y_lt_1_squared_residual_share':float(energy[wake].sum()/total) if total else 0,
            'top_points':top}
    if 'Residual_LM_RE_THETA_T' not in stats['residual_fields']:
        raise ValueError('Transition residual output missing; inspect exported names')
    (root/'hotspots.json').write_text(json.dumps(stats,indent=2)+'\n')
    return stats


def campaign(destination,source=SOURCE,iteration_offset=5406,surface=False):
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable identity differs')
    source=Path(source)
    checkpoint=source/'restart_flow.dat';digest=binary_hash(checkpoint)
    text=(source/'case.cfg').read_text()
    outputs='(RESTART, PARAVIEW_ASCII, SURFACE_PARAVIEW_ASCII)' if surface else '(RESTART, PARAVIEW_ASCII)'
    volume='(COORDINATES, SOLUTION, PRIMITIVE, RESIDUAL)' if surface else '(COORDINATES, SOLUTION, RESIDUAL)'
    for key,value in [('OUTPUT_FILES',outputs),('VOLUME_OUTPUT',volume)]:
        text,n=re.subn(rf'^{key}\s*=.*$',f'{key}= {value}',text,flags=re.MULTILINE)
        if n!=1:raise ValueError(key)
    config=root/'input.cfg';config.write_text(text)
    spec={'source':str(source),'checkpoint_sha256':digest,'extra_updates':1,
          'purpose':'Locate pointwise algebraic residuals without modifying accepted/source runs',
          'warning':'LinSysRes fields are not assumed equal to history RMS normalization'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    result=run(EXECUTABLE,config,source/'ogrid_e387.su2',root/'probe',iterations=1,
               threads=1,timeout_s=180,restart_source=checkpoint,iteration_offset=iteration_offset,
               history_fields=HISTORY)
    if result['status']!='batch_completed' or result['history_rows']!=1:
        raise RuntimeError('Output probe incomplete')
    vtk=root/'probe/flow.vtk';raw=vtk.read_bytes()
    (root/'probe/flow.vtk.gz').write_bytes(gzip.compress(raw,mtime=0))
    manifest={'vtk_sha256':binary_hash(vtk),
        'compressed_sha256':binary_hash(root/'probe/flow.vtk.gz'),
        'source_preserved':binary_hash(checkpoint)==digest}
    if surface:manifest['surface_vtk_sha256']=binary_hash(root/'probe/surface_flow.vtk')
    (root/'export_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    stats=analyze(root)
    print(json.dumps({'fields':stats['field_names'],'mesh_quality':{k:stats[k] for k in [
        'minimum_scaled_corner_jacobian','nonpositive_scaled_corner_cells','maximum_edge_length_ratio']},
        'hotspots':{k:v['top_points'][0] for k,v in stats['residual_fields'].items()}},indent=2),flush=True)
    return stats


if __name__=='__main__':
    import sys
    campaign(sys.argv[1])
