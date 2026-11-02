"""Independent polynomial recovery and rejection checks for stage 1."""
from pathlib import Path
import json
import sys
from copy import deepcopy
from types import SimpleNamespace
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from build_helical_baseline import reconstruct, build, DEFAULT_INPUT
from reproduce_blade import Blade


def main():
    original=json.loads(DEFAULT_INPUT.read_text())
    synthetic=deepcopy(original)
    # A known cubic tensor-polynomial, checked away from input stations.
    u=np.array([0,1/3,2/3,1]);v=np.array([0,1/3,2/3,1])
    U,V=np.meshgrid(u,v,indexing='ij')
    xyz=np.stack([2+U+V*U,7*V+U**2,3*U**3-2*V**2],axis=-1)
    patch={'degree_u':3,'degree_v':3,'knots_u':[0]*4+[1]*4,'knots_v':[0]*4+[1]*4,
           'parameter_bounds':[0,1,0,1],'sample_parameters_u':u.tolist(),
           'sample_parameters_v':v.tolist(),'points_mm':xyz.tolist()}
    synthetic['patches']={'63':deepcopy(patch),'101':deepcopy(patch)}
    data,_=reconstruct(synthetic);model=Blade.__new__(Blade);model.data=data
    p=model.point(63,.237,.681)
    expected=np.array([2+.237+.681*.237,7*.681+.237**2,3*.237**3-2*.681**2])
    assert np.linalg.norm(p-expected)<1e-12
    malformed=deepcopy(original);malformed['patches']['63']['points_mm'][0][0][0]=float('nan')
    try:reconstruct(malformed)
    except ValueError:pass
    else:raise AssertionError('Non-finite profile input accepted')
    # In-memory invalid inputs must fail before any output directory is created.
    rejected=ROOT/'tmp/rejected_baseline_export'
    existed=rejected.exists()
    moved=deepcopy(original)
    for patch in moved['patches'].values():
        samples=np.array(patch['points_mm']);samples[:,:,0]+=5;patch['points_mm']=samples.tolist()
    p=SimpleNamespace(read_text=lambda:json.dumps(moved))
    try:build(p,rejected)
    except ValueError as error:assert 'Baseline surface error' in str(error)
    else:raise AssertionError('Changed shape published as verified baseline')
    assert rejected.exists()==existed
    metadata=deepcopy(original);metadata['construction_helix']['pitch_mm_per_turn']=900
    p=SimpleNamespace(read_text=lambda:json.dumps(metadata))
    try:build(p,rejected)
    except ValueError as error:assert 'variations are not implemented' in str(error)
    else:raise AssertionError('Unsupported metadata-only pitch change accepted')
    print('PASS: known polynomial recovery, non-finite rejection, changed-baseline rejection, unsupported pitch rejection')


if __name__=='__main__':main()
