"""Controlled straight/phase-shifted inputs for CAD-adapter verification."""
import copy
import json
from pathlib import Path
import numpy as np
from aero.evaluator import OperatingPoint, _hash
from aero.strip_dms import strip_dms
from aero.dms import StraightRotor, straight_dms
from aero.benchmark_polars import NACA0021Fixture
from aero.blade_element import rotation


def synthetic_geometry(radius=.0483,height=.16258,chord=.02163,count=3,phases=(0.,0.,0.)):
    stations=[]
    for i,phase in enumerate(phases):
        transform=rotation(phase)
        stations.append({'height_m':height*i/(len(phases)-1),'height_integration_weight_m':height/(len(phases)-1)*(.5 if i in [0,len(phases)-1] else 1.),
            'shape':{'shape_id':'synthetic_naca0021','chord_m':chord},
            'quarter_chord_m':(transform@np.array([0.,height*i/(len(phases)-1),radius])).tolist(),
            'strip_frame':{'chord':(transform@np.array([1.,0,0])).tolist(),
                'normal':(transform@np.array([0.,0,-1])).tolist(),'span':[0.,1.,0.]}})
    return {'units':'SI','model':'horizontal_strip_geometry_v1','rotation_axis':[0,-1,0],
        'blade_count':count,'active_blade_height_m':height,'stations':stations,
        'reference_geometry':{'radius_m':radius,'area_m2':2*radius*height,'definition':'synthetic_straight_diameter_times_height'}}


def benchmark(destination):
    out=Path(destination);out.mkdir(parents=True,exist_ok=False)
    polars=NACA0021Fixture();op=OperatingPoint(3.1,3.,kinematic_viscosity_m2_s=3.1*.0966/1500000.)
    straight=straight_dms(StraightRotor(.0483,.16258,.02163,3),polars,3.1,3.,
        rho=op.rho_kg_m3,mu=op.rho_kg_m3*op.kinematic_viscosity_m2_s,streamtubes=15)
    rows=[]
    for name,phases in [('straight',(0.,0.,0.)),('nonlinear_phase',(0.,.3,1.2))]:
        geometry=synthetic_geometry(phases=phases)
        result=strip_dms(geometry,{'synthetic_naca0021':polars},op,1,streamtubes=15)
        (out/f'{name}.json').write_text(json.dumps({'geometry':geometry,'result':result},indent=2)+'\n')
        rows.append({'case':name,'status':result['status'],'cp':None if result['metrics'] is None else result['metrics']['cp'],
            'cp_difference_from_straight':None if not result['metrics'] or not straight['metrics'] else result['metrics']['cp']-straight['metrics']['cp']})
    (out/'straight_reference.json').write_text(json.dumps(straight,indent=2)+'\n')
    summary={'cases':rows,'reference_status':straight['status'],'reference_cp':None if not straight['metrics'] else straight['metrics']['cp'],
        'scope':'CAD adapter consistency with strict straight development solver, not QBlade or experimental validation',
        'source_sha256_lf':{name:_hash(name) for name in ['aero/strip_dms.py','aero/strip_benchmark.py','aero/dms.py']},
        'actual_design_eligible':False}
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    return summary


if __name__=='__main__':print(json.dumps(benchmark('output/strip_adapter/20261111'),indent=2))
