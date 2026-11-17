import gzip
import hashlib
import json
from pathlib import Path
import unittest
from aero.e387_scalar_step_comparison import SOURCE,AUDIT
from aero.e387_checkpoint_continuation import snapshot
from aero.su2_backend import binary_hash,read_history
from aero.su2_convergence import assess
from aero.su2_continuation_report import options
from aero.su2_surface_stabilization import wall_comparison

ROOT=Path('output/e387_scalar_step_comparison/20261116/matched100')


class ScalarStepTests(unittest.TestCase):
    ROOT=ROOT
    def test_matched_inputs_single_shared_factor_and_preserved_control(self):
        ROOT=self.ROOT
        spec=json.loads((ROOT/'experiment.json').read_text());report=json.loads((ROOT/'comparison.json').read_text())
        self.assertEqual(binary_hash(AUDIT),spec['audit_sha256'])
        for name,sha in spec['source_sha256'].items():self.assertEqual(binary_hash(SOURCE/name),sha)
        a,b=options(ROOT/'r1/case.cfg'),options(ROOT/'r2/case.cfg');original=options(SOURCE/'case.cfg')
        self.assertEqual({k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)},{'CFL_REDUCTION_TURB'})
        self.assertEqual(a['CFL_REDUCTION_TURB'],'1.0');self.assertEqual(b['CFL_REDUCTION_TURB'],'2.0')
        self.assertEqual({k for k in original.keys()|a.keys() if original.get(k)!=a.get(k)},{'ITER'})
        for label in ['r1','r2']:
            folder=ROOT/label;batch=json.loads((folder/'run.json').read_text())
            self.assertEqual(batch['threads'],1);self.assertEqual(batch['iteration_offset'],1309)
            self.assertEqual(batch['executable_sha256'],spec['executable_sha256'])
            self.assertEqual(binary_hash(folder/'restart_input.dat'),spec['source_sha256']['restart_flow.dat'])
            for name in ['case.cfg','restart_input.dat']:self.assertEqual(binary_hash(folder/name),batch['input_sha256'][name])
            self.assertEqual(hashlib.sha256(gzip.decompress((folder/'mesh.su2.gz').read_bytes())).hexdigest(),spec['mesh_sha256'])
        self.assertTrue(all(report['source_preserved'].values()));self.assertTrue(report['audit_preserved'])

    def test_complete_evidence_and_unqualified_diagnostic_scope(self):
        ROOT=self.ROOT
        report=json.loads((ROOT/'comparison.json').read_text())
        self.assertFalse(report['candidate_promoted']);self.assertFalse(report['aerodynamic_validated'])
        self.assertFalse(report['actual_design_eligible']);self.assertIsNone(report['qualified_coefficients'])
        for label,case in report['cases'].items():
            folder=ROOT/label;batch=json.loads((folder/'run.json').read_text())
            self.assertEqual(batch['status'],case['batch_status']);self.assertIsNone(case['qualified_coefficients'])
            if batch['status']!='batch_completed':
                self.assertFalse(case['limited_numerical_checks_passed']);continue
            rows=read_history(folder/'history.csv');self.assertEqual(len(rows),100)
            self.assertTrue(all(r['Min CFL']==2 and r['Max CFL']==2 for r in rows))
            self.assertEqual(assess(rows),case['history_screen']);self.assertFalse(case['history_screen']['steady_history_screen_passed'])
            self.assertEqual({key:sum(r[key]>-6 for r in rows) for key in case['linear_target_misses']},case['linear_target_misses'])
            for key,means in case['residual_ten_means'].items():
                self.assertAlmostEqual(means['first'],sum(r[key] for r in rows[:10])/10.)
                self.assertAlmostEqual(means['last'],sum(r[key] for r in rows[-10:])/10.)
            if 'endpoint' in case:
                self.assertEqual(snapshot(folder,99,1309),case['endpoint'])
                self.assertEqual(wall_comparison(SOURCE/'surface_flow.vtk',folder/'surface_flow.vtk'),case['wall_changes_from_source'])
                for key,parts in case['force_components'].items():
                    self.assertAlmostEqual(parts['total'],rows[-1][key],delta=1e-6)
                    self.assertAlmostEqual(parts['total'],parts['pressure']+parts['friction']+parts['momentum'],delta=4e-6)
        if report['candidate_minus_control_final_ten_log_means']:
            for key,value in report['candidate_minus_control_final_ten_log_means'].items():
                self.assertAlmostEqual(value,report['cases']['r2']['residual_ten_means'][key]['last']-report['cases']['r1']['residual_ten_means'][key]['last'])
            a=read_history(ROOT/'r1/history.csv');b=read_history(ROOT/'r2/history.csv')
            for key,value in report['force_trace_max_absolute_differences'].items():
                self.assertEqual(value,max(abs(x[key]-y[key]) for x,y in zip(a,b)))


class RecoveredScalarStepTests(ScalarStepTests):
    ROOT=Path('output/e387_scalar_step_comparison/20261116/recovered100')

    def test_timeout_recovery_preserves_all_adverse_evidence_and_exact_prefixes(self):
        original=Path('output/e387_scalar_step_comparison/20261116/matched100');root=self.ROOT
        spec=json.loads((root/'experiment.json').read_text())
        failed=json.loads((original/'r1/run.json').read_text())
        self.assertTrue(failed['timed_out']);self.assertEqual(failed['status'],'failed')
        self.assertEqual(binary_hash(original/'r1/run.json'),spec['recovery']['failed_control_record_sha256'])
        replay=json.loads((root/'r1_replay.json').read_text());self.assertTrue(replay['replay_verified'])
        old_rows=read_history(original/'r1/history.csv');new_rows=read_history(root/'r1/history.csv')
        self.assertEqual(new_rows[:len(old_rows)],old_rows);self.assertEqual(len(new_rows),100)
        self.assertEqual(binary_hash(original/'r1/case.cfg'),binary_hash(root/'r1/case.cfg'))
        provenance=json.loads((root/'candidate_provenance.json').read_text())
        if provenance['mode']=='cached_original_candidate':
            for name,sha in provenance['input_and_record_sha256'].items():
                self.assertEqual(binary_hash(original/'r2'/name),sha);self.assertEqual(binary_hash(root/'r2'/name),sha)
        else:
            self.assertEqual(provenance['mode'],'timeout_recovery');self.assertTrue(provenance['replay']['replay_verified'])
            prior=read_history(original/'r2/history.csv')
            self.assertEqual(read_history(root/'r2/history.csv')[:len(prior)],prior)
