import gzip
import hashlib
import json
from pathlib import Path
import unittest
from aero.e387_lowmach_comparison import SOURCE, AUDIT, PROTECTED
from aero.e387_cfl_comparison import diagnostics
from aero.e387_measured_convergence import inspect_restart
from aero.su2_backend import binary_hash, read_history
from aero.su2_continuation_report import options
from aero.su2_convergence import assess
from aero.su2_surface_stabilization import wall_comparison

ROOT = Path('output/e387_lowmach_comparison/20261116/matched100')


class LowMachTests(unittest.TestCase):
    def test_matched_start_and_option_isolation(self):
        spec = json.loads((ROOT/'experiment.json').read_text())
        self.assertEqual(binary_hash(AUDIT), spec['audit_sha256'])
        self.assertEqual(set(spec['source_sha256']), set(PROTECTED))
        for name, sha in spec['source_sha256'].items(): self.assertEqual(binary_hash(SOURCE/name), sha)
        a, b = options(ROOT/'off/case.cfg'), options(ROOT/'on/case.cfg')
        self.assertEqual({k for k in a.keys() | b.keys() if a.get(k) != b.get(k)}, {'LOW_MACH_PREC'})
        self.assertEqual(a['LOW_MACH_PREC'], 'NO'); self.assertEqual(b['LOW_MACH_PREC'], 'YES')
        source = options(SOURCE/'case.cfg')
        self.assertEqual({k for k in source.keys() | a.keys() if source.get(k) != a.get(k)}, {'ITER','LOW_MACH_PREC'})
        for label in ['off','on']:
            folder = ROOT/label; batch = json.loads((folder/'run.json').read_text())
            self.assertEqual(batch['iteration_offset'], 702)
            self.assertEqual(batch['executable_sha256'], spec['executable_sha256'])
            self.assertEqual(binary_hash(folder/'restart_input.dat'), spec['source_sha256']['restart_flow.dat'])
            for name in ['case.cfg','restart_input.dat']:
                self.assertEqual(binary_hash(folder/name), batch['input_sha256'][name])
            self.assertEqual(hashlib.sha256(gzip.decompress((folder/'mesh.su2.gz').read_bytes())).hexdigest(), spec['mesh_sha256'])
            self.assertEqual(batch['input_sha256']['mesh.su2'], spec['mesh_sha256'])

    def test_archived_diagnostics_and_no_release(self):
        report = json.loads((ROOT/'comparison.json').read_text())
        self.assertTrue(report['audit_preserved']); self.assertTrue(all(report['source_preserved'].values()))
        self.assertFalse(report['candidate_promoted']); self.assertFalse(report['aerodynamic_validated'])
        self.assertFalse(report['actual_design_eligible']); self.assertIsNone(report['qualified_coefficients'])
        for label,case in report['cases'].items():
            self.assertIsNone(case['qualified_coefficients'])
            folder = ROOT/label; batch = json.loads((folder/'run.json').read_text())
            self.assertEqual(case['batch_status'], batch['status'])
            if batch['status'] != 'batch_completed':
                self.assertNotIn('history_screen', case)
                continue
            rows = read_history(folder/'history.csv'); self.assertEqual(len(rows), 100)
            self.assertTrue(all(r['Min CFL'] == 2 and r['Max CFL'] == 2 for r in rows))
            self.assertEqual(diagnostics(rows), case['diagnostics']); self.assertEqual(assess(rows), case['history_screen'])
            self.assertFalse(case['history_screen']['steady_history_screen_passed'])
            self.assertEqual(inspect_restart(folder/'restart_flow.dat', 175775), case['restart'])
            self.assertEqual(wall_comparison(SOURCE/'surface_flow.vtk', folder/'surface_flow.vtk'), case['wall_changes_from_source'])
            self.assertEqual({key: sum(r[key] > -6 for r in rows) for key in case['linear_target_misses']}, case['linear_target_misses'])
