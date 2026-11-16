import gzip
import hashlib
import json
from pathlib import Path
import unittest
from aero.e387_acceleration import matched_budget,KEYS,SOURCE,CONTROL
from aero.e387_cfl_comparison import diagnostics
from aero.e387_measured_convergence import inspect_restart
from aero.su2_backend import binary_hash,read_history
from aero.su2_convergence import assess
from aero.su2_continuation_report import options

ROOT=Path('output/e387_acceleration/20261116/cfl2')


class AccelerationTests(unittest.TestCase):
    def test_nominal_budget_indexing(self):
        control=[{key:float(i+1) for key in KEYS} for i in range(100)]
        candidate=[{key:2.*(i+1) for key in KEYS} for i in range(100)]
        result=matched_budget(control,candidate)
        self.assertEqual(result['control_updates'],100);self.assertEqual(result['candidate_updates'],50)
        self.assertTrue(all(v['candidate_minus_control']==0 for v in result['endpoint_fields'].values()))
        with self.assertRaises(ValueError):matched_budget(control[:-1],candidate)

    def test_archived_candidate_and_control_identity(self):
        spec=json.loads((ROOT/'experiment.json').read_text());report=json.loads((ROOT/'analysis.json').read_text())
        folder=ROOT/'cfl2';batch=json.loads((folder/'run.json').read_text())
        self.assertEqual(batch['status'],'batch_completed');self.assertEqual(batch['iteration_offset'],301)
        self.assertEqual(binary_hash(SOURCE/'run/restart_flow.dat'),spec['source_restart_sha256'])
        self.assertEqual(binary_hash(folder/'restart_input.dat'),spec['source_restart_sha256'])
        self.assertEqual(binary_hash(CONTROL/'case.cfg'),spec['control_case_sha256'])
        self.assertEqual(binary_hash(CONTROL/'history.csv'),spec['control_history_sha256'])
        a,b=options(CONTROL/'case.cfg'),options(folder/'case.cfg')
        self.assertEqual({k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)},{'CFL_NUMBER'})
        self.assertEqual(b['CFL_NUMBER'],'2.0');self.assertEqual(b['CFL_ADAPT'],'NO')
        rows=read_history(folder/'history.csv');control=read_history(CONTROL/'history.csv')
        self.assertEqual(len(rows),100)
        self.assertTrue(all(row['Min CFL']==2 and row['Max CFL']==2 for row in rows))
        for value in report['initial_local_step_candidate_over_control'].values():self.assertAlmostEqual(value,2.,places=8)
        self.assertEqual(diagnostics(rows),report['candidate_diagnostics'])
        self.assertEqual(matched_budget(control,rows),report['nominal_budget'])
        self.assertEqual(assess(rows),report['candidate_history_screen'])
        self.assertEqual(inspect_restart(folder/'restart_flow.dat',spec['mesh_points']),report['finite_checkpoint'])
        self.assertEqual(hashlib.sha256(gzip.decompress((folder/'mesh.su2.gz').read_bytes())).hexdigest(),spec['mesh_sha256'])
        self.assertTrue(report['source_preserved']);self.assertTrue(report['control_history_preserved'])
        self.assertFalse(report['candidate_promoted']);self.assertFalse(report['aerodynamic_validated'])
        self.assertFalse(report['actual_design_eligible']);self.assertIsNone(report['qualified_coefficients'])
