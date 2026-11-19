"""Geometry-only fan-resolution experiment; accepted reference remains untouched."""
import gzip
import json
from pathlib import Path
import subprocess
import sys
import numpy as np
from scipy.spatial import cKDTree
from aero.e387_boundary_mesh import campaign,read_su2,boundary_loop,PACKAGE
from aero.su2_backend import binary_hash

BASE=Path('output/e387_boundary_mesh/20261115/pilot16')
GENERATOR=Path('aero/e387_boundary_mesh.py')
BOX=[.998,1.005,.003,.009]


def adjacent_area_ratios(points,cells,box):
    pairs=[];areas=[]
    for size in (3,4):
        ids=np.array([c for c in cells if len(c)==size],int)
        if not len(ids):continue
        xy=points[ids];a=.5*abs(np.sum(xy[:,:,0]*np.roll(xy[:,:,1],-1,axis=1)-xy[:,:,1]*np.roll(xy[:,:,0],-1,axis=1),axis=1))
        if np.any(a<=0):raise ValueError('Nonpositive area')
        pairs.append(np.sort(np.stack([ids,np.roll(ids,-1,axis=1)],axis=-1).reshape(-1,2),axis=1));areas.append(np.repeat(a,size))
    edges,inverse,counts=np.unique(np.vstack(pairs),axis=0,return_inverse=True,return_counts=True)
    values=np.concatenate(areas);low=np.full(len(edges),np.inf);high=np.zeros(len(edges))
    np.minimum.at(low,inverse,values);np.maximum.at(high,inverse,values)
    mid=points[edges].mean(axis=1);xmin,xmax,ymin,ymax=box
    mask=(counts==2)&(mid[:,0]>=xmin)&(mid[:,0]<=xmax)&(mid[:,1]>=ymin)&(mid[:,1]<=ymax)
    ratio=high[mask]/low[mask]
    if not len(ratio):raise ValueError('Empty comparison box')
    i=np.argmax(ratio);return {'shared_edges':int(mask.sum()),'quantiles':np.quantile(ratio,[0,.5,.95,1]).tolist(),
        'maximum':float(ratio[i]),'maximum_edge_xy':points[edges[mask][i]].tolist()}


def boundary_match(a,b):
    if len(a)!=len(b):return {'same_count':False,'maximum_distance':None,'one_to_one':False}
    d,m=cKDTree(a).query(b)
    return {'same_count':True,'maximum_distance':float(d.max()),'one_to_one':len(np.unique(m))==len(a)}


def prepare(destination):
    report=json.loads((BASE/'mesh_report.json').read_text());archive=json.loads((BASE/'archive.json').read_text())
    if binary_hash(BASE/'mesh.su2')!=archive['mesh_sha256']:raise ValueError('Original mesh differs')
    if binary_hash(PACKAGE/'gmsh.py')!=report['gmsh_python_sha256'] or binary_hash(PACKAGE/'gmsh-4.15.dll')!=report['gmsh_dll_sha256']:raise ValueError('Original mesher binaries differ')
    p,c,_=read_su2(BASE/'mesh.su2');baseline=adjacent_area_ratios(p,c,BOX)
    root=Path(destination);root.mkdir(parents=True,exist_ok=False);(root/'.gitignore').write_text('mesh.su2\n')
    spec={'baseline':str(BASE),'baseline_sha256':{n:binary_hash(BASE/n) for n in ['mesh.su2','mesh.su2.gz','spec.json','archive.json','mesh_report.json','inspection.json','generator_snapshot.py','refined_reference.csv']},
        'generator_sha256':binary_hash(GENERATOR),'candidates':[7,28],'box':BOX,'baseline_box_metrics':baseline,
        'hypothesis':'Increasing trailing-edge fan angular resolution may reduce the observed abrupt cell-size transition while preserving the original airfoil and boundary-layer settings.',
        'controls':'Reproduce fan7 mesh exactly before fan28. All original generator parameters, contour,1e-5 first height,1.1 layer ratio,.005 BL thickness,.001 core size,algorithm6 and pinned single-thread Gmsh4.15.2 stay unchanged. Only fan resolution changes.',
        'acceptance':'Exact fan7 SU2 SHA256 reproduction; candidate topology/positive-corner screen; Airfoil/Farfield boundary nodes match one-to-one within1e-12 with equal counts; first-height maximum<=1.05e-5; global minimum scaled corner>=.1; upper-fan-box maximum shared-edge area ratio <=50% of baseline and <=4. At most400000 candidate nodes. These are prospective geometry-development screens, not CFD acceptance.',
        'resources':'Two serial mesh builds, each subprocess timeout180 seconds, no CFD. Native CAD/reference artifacts preserved. Do not automatically sweep other fan counts.',
        'manual':'https://gmsh.info/doc/texinfo/#Mesh-options (Mesh.BoundaryLayerFanElements); BoundaryLayer field fan points are already configured at the two trailing-edge endpoints.',
        'limits':'Changing one mesher option can retriangulate the outer interior as well; not a frozen local patch. Geometry/gradation improvement does not establish convergence, accuracy, causal mechanism or eligibility for DMS labels.'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    print(json.dumps(baseline,indent=2))


def protected(root):
    spec=json.loads((Path(root)/'experiment.json').read_text())
    checks={n:binary_hash(BASE/n)==sha for n,sha in spec['baseline_sha256'].items()}
    if not all(checks.values()):raise ValueError('Original baseline changed')
    return checks


def build_case(root, count):
    folder = root / f'fan{count}'
    if folder.exists():
        raise FileExistsError(folder)
    cmd = [sys.executable, '-m', 'aero.e387_boundary_mesh', str(folder),
           '--resample', '--spacing-scale', '.5', '--smooth-spline',
           '--layer-thickness', '.005', '--core-min-size', '.001', '--dense-reference',
           '--fan-elements-per-pi', str(count)]
    with (root / f'fan{count}_console.log').open('x') as log:
        subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, timeout=180, check=True)


def run_builds(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text())
    if binary_hash(GENERATOR)!=spec['generator_sha256']:raise ValueError('Registered generator differs')
    for count in [7,28]:
        protected(root);folder=root/f'fan{count}'
        build_case(root, count)
        if count==7 and binary_hash(folder/'mesh.su2')!=spec['baseline_sha256']['mesh.su2']:raise ValueError('Baseline replay not exact; stop before candidate')
        raw=folder/'mesh.su2';(folder/'mesh.su2.gz').write_bytes(gzip.compress(raw.read_bytes(),mtime=0))
    analyze(root)


def amended_control(root):
    amendment = json.loads((root / 'amendment.json').read_text())
    for name, expected in amendment['input_sha256'].items():
        if binary_hash(root / name) != expected:
            raise ValueError(f'Amended control evidence changed: {name}')
    audit = json.loads((root / 'control_audit.json').read_text())
    spec = json.loads((root / 'experiment.json').read_text())
    if not (audit['equivalent'] and audit['same_specification'] and audit['same_reference_contour_file']
            and audit['registration_sha256'] == binary_hash(root / 'experiment.json')
            and audit['original_sha256'] == spec['baseline_sha256']['mesh.su2']
            and audit['replay_sha256'] == binary_hash(root / 'fan7/mesh.su2')
            and spec['generator_sha256'] == binary_hash(GENERATOR)):
        raise ValueError('Control mesh failed the amended replay check')
    return True


def run_candidate(destination):
    root = Path(destination)
    protected(root)
    amended_control(root)
    build_case(root, 28)
    raw = root / 'fan28/mesh.su2'
    raw.with_suffix('.su2.gz').write_bytes(gzip.compress(raw.read_bytes(), mtime=0))
    return analyze(root)


def analyze(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text());data={}
    bp,_,bm=read_su2(BASE/'mesh.su2')
    for count in [7,28]:
        folder=root/f'fan{count}';p,c,m=read_su2(folder/'mesh.su2');r=json.loads((folder/'mesh_report.json').read_text())
        boundary={name:boundary_match(boundary_loop(bp,bm[name]),boundary_loop(p,m[name])) for name in ['Airfoil','Farfield']}
        data[str(count)]={'mesh_sha256':binary_hash(folder/'mesh.su2'),'compressed_mesh_sha256':binary_hash(folder/'mesh.su2.gz'),
            'nodes':len(p),'cells':len(c),'minimum_scaled_corner':r['minimum_scaled_corner_jacobian'],
            'geometry_topology_passed':r['geometry_mesh_screen_passed'],'first_height_max':r['wall_normal_cell_height_quantiles'][-1],
            'boundary_match':boundary,'box_metrics':adjacent_area_ratios(p,c,spec['box'])}
    candidate=data['28'];control=data['7'];replay=control['mesh_sha256']==spec['baseline_sha256']['mesh.su2']
    unchanged=all(v['same_count'] and v['one_to_one'] and v['maximum_distance']<=1e-12 for v in candidate['boundary_match'].values())
    ratio=candidate['box_metrics']['maximum']/control['box_metrics']['maximum']
    alternate = amended_control(root) if (root/'amendment.json').exists() else False
    control_spec = json.loads((root/'fan7/spec.json').read_text())
    revised_spec = json.loads((root/'fan28/spec.json').read_text())
    expected_spec = dict(control_spec, fan_elements_per_pi=28)
    matched_settings = revised_spec == expected_spec and control_spec['fan_elements_per_pi'] == 7
    passed=bool((replay or alternate) and matched_settings and unchanged and candidate['geometry_topology_passed'] and candidate['minimum_scaled_corner']>=.1 and
                candidate['first_height_max']<=1.05e-5 and candidate['nodes']<=400000 and ratio<=.5 and candidate['box_metrics']['maximum']<=4)
    result={'cases':data,'exact_baseline_reproduction':replay,'amended_control_equivalent':alternate,
        'only_fan_setting_changed':matched_settings,'boundaries_preserved':unchanged,
        'candidate_to_baseline_maximum_area_ratio':ratio,'geometry_development_screen_passed':passed,
        'protected':protected(root),'cfd_mesh_accepted':False,'aerodynamic_validated':False,'root_cause_established':False,
        'qualified_coefficients':None,'limits':spec['limits']}
    (root/'analysis.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
    return result


if __name__=='__main__':
    import sys
    {'prepare':prepare,'run':run_builds,'candidate':run_candidate,'analyze':analyze}[sys.argv[1]](sys.argv[2])
