import json
from pathlib import Path
import unittest
from aero.su2_backend import read_history,binary_hash

ROOT=Path('output/su2_low_re/20261111')


class LowReTests(unittest.TestCase):
    def test_supplied_models_execute_without_polar_promotion(self):
        for name in ['sst_lm_21','sa_lm_21']:
            report=json.loads((ROOT/name/'run.json').read_text())
            history=read_history(ROOT/name/'history.csv')
            self.assertEqual(report['status'],'batch_completed')
            self.assertEqual(report['threads'],1)
            self.assertEqual(len(history),21)
            self.assertEqual(history[-1]['Inner_Iter'],20)
            for key in ['rms[LM_1]','rms[LM_2]','CL','CD']:self.assertIn(key,history[-1])
            self.assertIsNone(report['metrics'])
            self.assertFalse(report['aerodynamic_validated'])
            cfg=(ROOT/name/'case.cfg').read_text()
            self.assertEqual(cfg.count('HISTORY_OUTPUT='),1)
            self.assertIn('KIND_TRANS_MODEL= LM',cfg)
            self.assertIn('REYNOLDS_NUMBER= 200000.0',cfg)
            for file,digest in report['input_sha256'].items():self.assertEqual(binary_hash(ROOT/name/file),digest)

    def test_provenance_and_noncomparable_parallel_reference_are_explicit(self):
        summary=json.loads((ROOT/'summary.json').read_text())
        self.assertFalse(summary['physical_benchmark_passed'])
        self.assertTrue(summary['transition_backend_execution_verified'])
        for name,item in summary['reference_input_sources'].items():self.assertEqual(binary_hash(ROOT/name),item['sha256'])
        for run in summary['runs']:
            self.assertFalse(run['converged_polar_point'])
            self.assertIsNone(run['qualified_cl'])
