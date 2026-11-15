import json
from pathlib import Path
import unittest
import numpy as np
from aero.su2_backend import binary_hash,read_history
from aero.su2_continuation_report import changed_options,options
from aero.su2_regional_evolution import regional_comparison,BASE,SOURCE,read_export

ROOT=Path('output/su2_linear_effort/20261115/regional_evolution')


class RegionalEvolutionTests(unittest.TestCase):
    def test_analytic_region_counts_norms_and_centroids(self):
        points=np.array([[-.1,0,0],[.5,0,0],[2.,0,0],[4.,0,0]])
        residuals=['Residual_Density','Residual_LM_intermittency','Residual_LM_RE_THETA_T']
        states=['Density','LM_gamma','LM_Re_t']
        initial={k:np.ones(4) for k in residuals+states}
        final={k:np.full(4,2. if k in residuals else 1.5) for k in initial}
        r=regional_comparison(points,initial,final)
        self.assertEqual(r['regions']['near_airfoil']['point_count'],2)
        self.assertEqual(r['regions']['downstream']['point_count'],2)
        for region in r['regions'].values():
            for v in region['residual_rms'].values():self.assertEqual(v['final_over_initial'],2.)
            for v in region['state_relative_l2_change'].values():self.assertAlmostEqual(v,.5)
        for centers in r['squared_residual_centroids_xy'].values():
            np.testing.assert_allclose(centers['initial'],[1.6,0])
            np.testing.assert_allclose(centers['final'],[1.6,0])

    def test_controlled_interval_and_baseline_probe_alignment(self):
        spec=json.loads((ROOT/'experiment.json').read_text())
        self.assertEqual(binary_hash(SOURCE/'restart_flow.dat'),spec['checkpoint_sha256'])
        self.assertEqual(binary_hash(BASE/'export_manifest.json'),spec['baseline_manifest_sha256'])
        self.assertEqual(changed_options(options(SOURCE/'case.cfg'),options(ROOT/'interval/case.cfg')),
                         {'ITER':{'old':'301','new':'100'}})
        rows=read_history(ROOT/'interval/history.csv')
        self.assertEqual(len(rows),100)
        baseline=read_history(BASE/'probe/history.csv')[0]
        for key in ['CL','CD','rms[LM_2]']:
            self.assertEqual(rows[0][key],baseline[key])
        a,initial=read_export(BASE);b,final=read_export(ROOT/'endpoint')
        np.testing.assert_array_equal(a,b)
        actual=regional_comparison(a,initial,final)
        saved=json.loads((ROOT/'comparison.json').read_text())
        self.assertEqual(actual['regions'],saved['regions'])
        self.assertFalse(saved['actual_design_eligible'])
        self.assertIsNone(saved['qualified_coefficients'])
