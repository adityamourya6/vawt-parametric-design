import json
from pathlib import Path
import tempfile
import unittest
from aero.e387_initialization_audit import initial_scalars, trace_state
from aero.su2_backend import binary_hash


class InitializationAuditTests(unittest.TestCase):
    def test_low_intensity_formula_and_units(self):
        x = initial_scalars(.001, viscosity_ratio=10)
        self.assertAlmostEqual(x['re_theta_inf'], 1136.5272)
        self.assertAlmostEqual(x['k_inf'], 5.4e-9)
        self.assertAlmostEqual(x['omega_inf'], .0018)
        y = initial_scalars(.0006)
        self.assertAlmostEqual(y['re_theta_inf'], 1199.14432)
        self.assertAlmostEqual(y['k_inf']/x['k_inf'], .36)
        self.assertAlmostEqual(y['omega_inf']/x['omega_inf'], 3.6)
        with self.assertRaises(ValueError): initial_scalars(.1)

    def test_input_alias_does_not_count_failed_attempt_updates(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); fresh = root/'fresh'; failed = root/'failed'; fresh.mkdir(); failed.mkdir()
            (fresh/'case.cfg').write_text('RESTART_SOL= NO\n')
            (fresh/'history.csv').write_text('Inner_Iter\n0\n1\n')
            (fresh/'restart_flow.dat').write_bytes(b'native-state-two')
            (fresh/'run.json').write_text(json.dumps({'status':'batch_completed','history_rows':2,'iteration_offset':0,'restart':None}))
            (failed/'case.cfg').write_text('RESTART_SOL= YES\n')
            (failed/'restart_input.dat').write_bytes((fresh/'restart_flow.dat').read_bytes())
            sha = binary_hash(fresh/'restart_flow.dat')
            meta = {'status':'failed','history_rows':88,'iteration_offset':2,
                    'restart':{'source':str(fresh/'restart_flow.dat'),'copied_input':'restart_input.dat','sha256':sha,'iteration_offset':2}}
            (failed/'run.json').write_text(json.dumps(meta))
            count, chain = trace_state(failed/'restart_input.dat')
            self.assertEqual(count, 2); self.assertEqual(chain[-1]['kind'], 'input_alias_no_updates')
            meta['iteration_offset'] = 90
            (failed/'run.json').write_text(json.dumps(meta))
            with self.assertRaisesRegex(ValueError, 'offset'): trace_state(failed/'restart_input.dat')
            meta['iteration_offset'] = 2
            (failed/'run.json').write_text(json.dumps(meta))
            (failed/'restart_input.dat').write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'identity'): trace_state(failed/'restart_input.dat')

    def test_archive_keeps_audit_separate_from_convergence(self):
        r = json.loads(Path('output/e387_initialization_audit/20261118/reference_route/audit.json').read_text())
        self.assertEqual(r['additional_cfd_updates'], 0)
        self.assertEqual(len(r['tagged_source']), 4)
        self.assertFalse(r['convergence_demonstrated']); self.assertFalse(r['root_cause_established'])
        self.assertFalse(r['actual_design_eligible']); self.assertIsNone(r['qualified_coefficients'])
        for c in r['lineages'].values():
            self.assertEqual(c['completed_lineage_updates'], 2034)
            self.assertTrue(any(s['kind']=='input_alias_no_updates' and s['batch_status']=='failed' for s in c['chain']))
            for s in c['chain']: self.assertEqual(binary_hash(s['file']), s['sha256'])
