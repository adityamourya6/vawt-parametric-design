import json
from pathlib import Path
import unittest
from statistics import mean
from aero.e387_developed_cfl_probe import CONTROL,SOURCE
from aero.su2_backend import binary_hash,read_history
from aero.e387_measured_convergence import inspect_restart

ROOT=Path('output/e387_developed_cfl/20261119/matched10')


class DevelopedCflArchiveTests(unittest.TestCase):
    def test_protected_cached_control_and_candidate_endpoint(self):
        spec=json.loads((ROOT/'experiment.json').read_text());r=json.loads((ROOT/'analysis.json').read_text())
        for folder,key in [(CONTROL,'control_sha256'),(SOURCE,'source_sha256')]:
            for name,sha in spec[key].items():self.assertEqual(binary_hash(folder/name),sha)
        self.assertTrue(r['feasibility_passed']);self.assertTrue(r['first_dt_scaling_verified'])
        self.assertEqual(r['paired_config_difference'],['CFL_NUMBER'])
        f=ROOT/'cfl20';self.assertEqual(binary_hash(f/'restart_input.dat'),spec['source_sha256']['restart_flow.dat'])
        self.assertEqual(inspect_restart(f/'restart_flow.dat',175775)['sha256'],binary_hash(f/'restart_flow_000009.dat'))
        self.assertEqual(binary_hash(f/'surface_flow.vtk'),binary_hash(f/'surface_flow_000009.vtk'))
        rows=read_history(f/'history.csv');self.assertEqual(len(rows),10)
        for v in rows:
            self.assertEqual(v['Min CFL'],20);self.assertEqual(v['Max CFL'],20)
            for k in ['LinSolRes','LinSolResTurb','LinSolResTrans']:self.assertLessEqual(v[k],-6)

    def test_mean_residual_screens_and_no_release(self):
        r=json.loads((ROOT/'analysis.json').read_text());s=r['screens']
        a=read_history(CONTROL/'history.csv');b=read_history(ROOT/'cfl20/history.csv')
        for key in ['rms[Rho]','rms[LM_1]','rms[LM_2]']:
            self.assertAlmostEqual(mean(v[key] for v in b[-3:])-mean(v[key] for v in a[-3:]),s['last_three_mean_log_rms_differences'][key])
        expected=all(s[k] for k in ['damping_screen_passed','residual_safeguards_passed','density_progress_screen_passed'])
        self.assertEqual(r['candidate_warrants_further_test'],r['feasibility_passed'] and expected)
        self.assertFalse(r['candidate_promoted']);self.assertIsNone(r['qualified_coefficients'])
        self.assertFalse(r['aerodynamic_validated']);self.assertFalse(r['physical_frequency_identified'])
