"""Three-TSR native comparison, retaining reference iteration failures."""
import hashlib
import itertools
import json
from pathlib import Path
import numpy as np
from aero.qblade_downstream_audit import compatibility_replay
from aero.qblade_reference import read_graph
from aero.match_qblade_cells import REFERENCE

OUTPUT=Path('output/qblade_compatibility/20261111')


def campaign(output=OUTPUT):
    output.mkdir(parents=True,exist_ok=False)
    speeds=read_graph(REFERENCE/'streamwise_velocity.txt')['curves']
    iterations=read_graph(REFERENCE/'iterations.txt')['curves']
    cps=read_graph(REFERENCE/'cp_curve.txt')['curves'][0]
    runs=[compatibility_replay(float(tsr)) for tsr in cps[:,0]]
    matrix=[[float(np.sqrt(np.mean((np.array([c['disk_m_s'] for c in run['cells']])-native[:,1])**2))) for native in speeds] for run in runs]
    assignments=sorted((sum(matrix[i][j] for i,j in enumerate(p)),p) for p in itertools.permutations(range(3)))
    rows=[]
    for i,run in enumerate(runs):
        curve=assignments[0][1][i]
        pred=np.array([c['disk_m_s'] for c in run['cells']]); native=speeds[curve]
        np.testing.assert_allclose([c['theta_deg'] for c in run['cells']],native[:,0],atol=1e-10)
        np.testing.assert_array_equal(native[:,0],iterations[curve][:,0])
        difference=pred-native[:,1]; failed=iterations[curve][:,1]>=500
        row={'tsr':float(cps[i,0]),'native_cp':float(cps[i,1]),'replay_cp':run['cp'],
            'cp_relative_error_percent':float(100*(run['cp']/cps[i,1]-1)),
            'native_curve_index_numerically_assigned':curve,
            'curve_identity_scope':'TSR2 isolated export verified; other curve identities inferred by unique minimum RMS permutation, not separate native exports',
            'native_iteration_limit_samples':int(sum(failed)),
            'native_iteration_limit_theta_deg':native[failed,0].tolist(),
            'max_disk_error_m_s':float(max(abs(difference))),
            'max_disk_error_excluding_native_iteration_limit_m_s':float(max(abs(difference[~failed]))),
            'constrained_replay_cells':run['constrained_cells'],
            'benchmark_validation_passed':False}
        for k,cell in enumerate(run['cells']):
            cell.update({'native_disk_m_s':float(native[k,1]),'disk_error_m_s':float(difference[k]),
                'native_iterations':float(iterations[curve][k,1]),'native_iteration_limit':bool(failed[k])})
        (output/f'tsr_{cps[i,0]:g}.json').write_text(json.dumps({'comparison':row,'replay':run},indent=2)+'\n')
        rows.append(row)
    result={'comparisons':rows,'speed_rms_assignment_matrix_m_s':matrix,
        'best_curve_permutation':list(assignments[0][1]),'best_assignment_total_rms':assignments[0][0],
        'runner_up_assignment_total_rms':assignments[1][0],
        'native_text_sha256_lf':{name:hashlib.sha256((REFERENCE/name).read_text().encode()).hexdigest() for name in ['streamwise_velocity.txt','iterations.txt','cp_curve.txt']},
        'replay_source_sha256_lf':hashlib.sha256(Path('aero/qblade_downstream_audit.py').read_text().encode()).hexdigest(),
        'benchmark_validation_passed':False,'actual_design_eligible':False}
    (output/'comparison.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


if __name__=='__main__':print(json.dumps(campaign(),indent=2))
