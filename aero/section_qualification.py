"""Actual baseline orientation and broad-angle feasibility, no polar promotion."""
import json
from pathlib import Path
import sys
import numpy as np
from aero.coverage import operating_coverage
from aero.evaluator import _hash
from aero.polars import PolarRequest
from aero.xfoil import run_polar

SOURCE=Path('output/aero_foundation/20261109/accepted_sections/doe1105base.json')
ANGLES=(-20.,-10.,0.,10.,20.,30.,40.,50.)


def orientation(geometry):
    rows=[]
    for i,station in enumerate(geometry['stations']):
        r=np.array(station['quarter_chord_m']);motion=np.cross([0,-1,0],r);motion/=np.linalg.norm(motion)
        chord=np.array(station['strip_frame']['chord'])
        rows.append({'station_index':i,'shape_id':station['shape']['shape_id'],
            'chord_dot_positive_motion':float(chord@motion),
            'positive_rotation_relative_chord_component':float(-chord@motion),
            'opposite_rotation_relative_chord_component':float(chord@motion)})
    return {'stations':rows,'leading_edge_assumption':'Exported rounded/farthest side LE, preserved sharp anchor TE; geometric convention, not physical proof',
        'recommended_diagnostic_motion_sign':-1,'operating_rotation_approved':False,
        'reason':'Opposite CAD phase makes rotation-induced relative flow enter the assumed LE, since LE-to-TE chord dot positive blade motion is positive',
        'coverage_by_motion':{str(sign):operating_coverage(geometry,winds=(4.,6.,8.),tsrs=(2.,3.,4.),motion_sign=sign) for sign in [1,-1]}}


def qualify(executable,destination):
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    geometry=json.loads(SOURCE.read_text());shape=geometry['stations'][8]['shape']
    result=orientation(geometry)
    result.update({'source_geometry':str(SOURCE),'source_geometry_sha256_lf':_hash(SOURCE),
        'pilot_station_index':8,'pilot_shape_id':shape['shape_id'],'pilots':[],
        'actual_design_eligible':False,'aerodynamic_validated':False})
    for panels in [160,240]:
        request=PolarRequest(shape['shape_id'],100000.,panels=panels,iterations=400,alpha_deg=ANGLES)
        polar=run_polar(request,shape['coordinates'],executable,root/f'midspan_p{panels}',timeout_s=20.)
        result['pilots'].append({'panels':panels,'converged_count':polar['converged_count'],
            'requested_count':polar['requested_count'],'samples':polar['samples'],'cache_key':polar['cache_key']})
        (root/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
        print(panels,polar['converged_count'],'/',polar['requested_count'],flush=True)
    a,b=result['pilots'];common=[]
    for x,y in zip(a['samples'],b['samples']):
        if x['status']==y['status']=='converged':
            common.append({'alpha_deg':x['alpha_deg'],'absolute_cl_difference':abs(x['cl']-y['cl']),
                'absolute_cd_difference':abs(x['cd']-y['cd'])})
    result['common_converged_panel_comparison']=common
    result['source_sha256_lf']={name:_hash(name) for name in ['aero/section_qualification.py','aero/xfoil.py']}
    (root/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


if __name__=='__main__':qualify(sys.argv[1],sys.argv[2])
