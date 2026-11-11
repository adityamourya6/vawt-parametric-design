import json
from pathlib import Path
import unittest
import numpy as np
from aero.benchmark_polars import NACA0021Fixture
from aero.dms import StraightRotor,straight_dms
from aero.dms_cell_audit import scalar_loading,vector_loading,finite_cell_loading


class CellAuditTests(unittest.TestCase):
    def test_frozen_failure_scalar_replay_and_finite_cell_limit(self):
        path=Path('output/aero_dms_development/20261110/checked/development_refine_30.json')
        d=json.loads(path.read_text()); cell=d['cells'][-1]; p=NACA0021Fixture()
        for a in [0.,.4,.7,.95]:
            scalar=scalar_loading(d['inputs'],cell,a,p,1.)['ct']
            vector=vector_loading(d['inputs'],cell,a,p,1.)
            self.assertAlmostEqual(scalar,vector,places=11)
            limit=finite_cell_loading(d['inputs'],cell,a,p,1.,100000)
            self.assertAlmostEqual(scalar,limit,places=7)

    def test_new_failed_results_retain_numerical_identity(self):
        class Missing:
            def lookup(self,a,re):
                from aero.polars import PolarUnavailable
                raise PolarUnavailable('missing fixture')
        result=straight_dms(StraightRotor(1.,2.,.1,3),Missing(),3.,2.,
            streamtubes=8,loading_factor=4.,a_max=.9)
        self.assertEqual(result['status'],'incomplete')
        self.assertEqual((result['streamtubes'],result['loading_factor'],result['a_max']),(8,4.,.9))
        self.assertIn('closure',result)
        self.assertIsNone(result['metrics'])

    def test_archived_failure_categories_and_independent_errors(self):
        root=Path('output/aero_dms_cell_audit/20261111/checked')
        rows=json.loads((root/'summary.json').read_text())
        self.assertEqual(sum(r['category']=='closure_branch_gap' for r in rows),3)
        self.assertEqual(sum(r['category']=='positive_residual_through_sampled_domain' for r in rows),2)
        self.assertLess(max(r['max_scalar_vector_ct_error'] for r in rows),1e-10)
        for row in rows:
            data=json.loads((root/(row['case']+'.json')).read_text())
            self.assertIsNone(data['metrics'])
            self.assertFalse(data['aerodynamic_validated'])
            if row['category']=='closure_branch_gap':
                self.assertGreater(row['residual_at_branch_left'],0)
                self.assertLess(row['residual_at_branch_right'],0)
