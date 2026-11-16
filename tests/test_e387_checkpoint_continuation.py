import gzip
import hashlib
import json
from pathlib import Path
import unittest
from aero.e387_checkpoint_continuation import SOURCE,POLICY,GUARDED
from aero.e387_measured_convergence import inspect_restart
from aero.su2_backend import binary_hash,read_history
from aero.su2_continuation_report import options
from aero.su2_convergence import assess
from aero.su2_surface_stabilization import wall_comparison

ROOT=Path('output/e387_checkpoint_continuation/20261116/block01')


class CheckpointContinuationTests(unittest.TestCase):
    def test_same_source_and_solver_with_output_only_changes(self):
        spec=json.loads((ROOT/'experiment.json').read_text());report=json.loads((ROOT/'analysis.json').read_text())
        folder=ROOT/'run';batch=json.loads((folder/'run.json').read_text())
        self.assertEqual(batch['threads'],1);self.assertEqual(batch['iteration_offset'],1008)
        self.assertEqual(batch['executable_sha256'],spec['executable_sha256'])
        self.assertEqual(binary_hash(POLICY),spec['policy_sha256']);self.assertEqual(binary_hash(GUARDED),spec['guard_replay_sha256'])
        for name,sha in spec['source_sha256'].items():self.assertEqual(binary_hash(SOURCE/name),sha)
        self.assertEqual(binary_hash(folder/'restart_input.dat'),spec['source_sha256']['restart_flow.dat'])
        for name in ['case.cfg','restart_input.dat']:self.assertEqual(binary_hash(folder/name),batch['input_sha256'][name])
        self.assertEqual(hashlib.sha256(gzip.decompress((folder/'mesh.su2.gz').read_bytes())).hexdigest(),spec['mesh_sha256'])
        self.assertEqual(batch['input_sha256']['mesh.su2'],spec['mesh_sha256'])
        a,b=options(SOURCE/'case.cfg'),options(folder/'case.cfg')
        self.assertEqual({k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}, {'OUTPUT_WRT_FREQ','WRT_RESTART_OVERWRITE','WRT_SURFACE_OVERWRITE'})
        self.assertEqual(b['OUTPUT_WRT_FREQ'],'100');self.assertEqual(b['ITER'],'301')
        self.assertEqual(b['LINEAR_SOLVER_ITER'],'80');self.assertEqual(b['LINEAR_SOLVER_ERROR'],'1E-6')
        self.assertEqual(b['CFL_NUMBER'],'2.0');self.assertEqual(b['LOW_MACH_PREC'],'YES')
        self.assertTrue(all(report['source_preserved'].values()))

    def test_full_history_window_end_states_and_late_wall_interval(self):
        report=json.loads((ROOT/'analysis.json').read_text());folder=ROOT/'run';rows=read_history(folder/'history.csv')
        self.assertTrue(report['full_budget_completed']);self.assertEqual(len(rows),301)
        self.assertEqual(report['lineage_completed_updates'],1309)
        self.assertEqual(assess(rows),report['history_screen'])
        self.assertEqual({key:sum(r[key]>-6 for r in rows) for key in report['linear_target_misses']},report['linear_target_misses'])
        self.assertTrue(all(r['Min CFL']==2 and r['Max CFL']==2 for r in rows))
        self.assertEqual([s['local_inner_iter'] for s in report['snapshots']],[100,200,300])
        self.assertEqual([s['completed_branch_updates'] for s in report['snapshots']],[101,201,301])
        self.assertEqual([s['completed_lineage_updates'] for s in report['snapshots']],[1109,1209,1309])
        for item in report['snapshots']:
            self.assertEqual(inspect_restart(folder/item['restart_file'],175775),item['restart'])
            self.assertEqual(binary_hash(folder/item['wall_file']),item['wall_sha256'])
        for left,right in zip(report['snapshots'],report['snapshots'][1:]):
            interval=report['wall_intervals'][f"{left['completed_branch_updates']}_to_{right['completed_branch_updates']}"]
            self.assertEqual(interval['completed_updates'],100)
            self.assertEqual(wall_comparison(folder/left['wall_file'],folder/right['wall_file']),interval['comparison'])
        self.assertTrue(all(report['base_equals_final_numbered'].values()))
        self.assertEqual(binary_hash(folder/'restart_flow.dat'),report['snapshots'][-1]['restart']['sha256'])
        self.assertFalse(report['aerodynamic_validated']);self.assertFalse(report['actual_design_eligible'])
        self.assertIsNone(report['qualified_coefficients'])
