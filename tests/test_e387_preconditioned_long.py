import json
import gzip
import hashlib
from pathlib import Path
import unittest
from aero.e387_preconditioned_long import SOURCE, THREAD_CHECK, longest_inner_miss_streak
from aero.su2_backend import binary_hash, read_history
from aero.su2_convergence import assess
from aero.su2_continuation_report import options
from aero.e387_measured_convergence import inspect_restart
from aero.su2_surface_stabilization import wall_comparison

ROOT=Path('output/e387_preconditioned_long/20261116/block01')


class LongTrialTests(unittest.TestCase):
    def test_stop_rule_resets_at_success_and_counts_all_systems(self):
        good={'LinSolRes':-6.,'LinSolResTurb':-7.,'LinSolResTrans':-8.}
        bad={**good,'LinSolRes':-5.99}; trans={**good,'LinSolResTrans':-5.99}
        self.assertEqual(longest_inner_miss_streak([bad]*4+[good]+[trans]*3),4)
        self.assertEqual(longest_inner_miss_streak([bad]*2+[trans]*3),5)
        self.assertEqual(longest_inner_miss_streak([good]*10),0)
        with self.assertRaises(ValueError): longest_inner_miss_streak([{**good,'LinSolRes':float('nan')}])

    def test_archived_inputs_history_and_no_physical_release(self):
        spec=json.loads((ROOT/'experiment.json').read_text()); report=json.loads((ROOT/'analysis.json').read_text())
        folder=ROOT/'run'; batch=json.loads((folder/'run.json').read_text())
        self.assertEqual(batch['threads'],1); self.assertEqual(batch['iteration_offset'],707)
        self.assertEqual(batch['executable_sha256'],spec['executable_sha256'])
        self.assertEqual(hashlib.sha256(gzip.decompress((folder/'mesh.su2.gz').read_bytes())).hexdigest(),spec['mesh_sha256'])
        self.assertEqual(batch['input_sha256']['mesh.su2'],spec['mesh_sha256'])
        self.assertEqual(binary_hash(THREAD_CHECK),spec['thread_decision_sha256'])
        for name,sha in spec['source_sha256'].items(): self.assertEqual(binary_hash(SOURCE/name),sha)
        self.assertEqual(binary_hash(folder/'restart_input.dat'),spec['source_sha256']['restart_flow.dat'])
        for name in ['case.cfg','restart_input.dat']: self.assertEqual(binary_hash(folder/name),batch['input_sha256'][name])
        a,b=options(SOURCE/'case.cfg'),options(folder/'case.cfg')
        self.assertEqual({k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)},{'ITER'})
        self.assertEqual(b['ITER'],'301'); self.assertEqual(b['LINEAR_SOLVER_ITER'],'80')
        self.assertEqual(b['LINEAR_SOLVER_ERROR'],'1E-6'); self.assertEqual(b['LOW_MACH_PREC'],'YES')
        self.assertEqual(b['CFL_NUMBER'],'2.0')
        rows=read_history(folder/'history.csv')
        self.assertEqual(len(rows),report['completed_updates'])
        self.assertEqual(report['lineage_completed_updates'],707+len(rows))
        self.assertEqual(report['fixed_cfl_verified'],all(r['Min CFL']==2 and r['Max CFL']==2 for r in rows))
        self.assertEqual(assess(rows),report['history_screen'])
        self.assertEqual({k:sum(r[k]>-6 for r in rows) for k in report['linear_target_misses']},report['linear_target_misses'])
        if report['restart']: self.assertEqual(inspect_restart(folder/'restart_flow.dat',175775),report['restart'])
        if report['wall_changes_from_source']:
            self.assertEqual(wall_comparison(SOURCE/'surface_flow.vtk',folder/'surface_flow.vtk'),report['wall_changes_from_source'])
        self.assertTrue(all(report['source_preserved'].values()))
        self.assertFalse(report['aerodynamic_validated']); self.assertFalse(report['actual_design_eligible'])
        self.assertIsNone(report['qualified_coefficients'])
