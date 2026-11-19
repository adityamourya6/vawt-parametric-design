import tempfile
from pathlib import Path
import unittest
import numpy as np
from aero.e387_cfl200_residuals import SOURCE,configuration
from aero.e387_hybrid_residuals import residual_summary
from aero.e387_residual_scaling import norms
from aero.su2_continuation_report import options


class ResidualProbeConfigTests(unittest.TestCase):
    def test_export_changes_only_budget_and_output(self):
        text=(SOURCE/'case.cfg').read_text();before=options(SOURCE/'case.cfg')
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'case.cfg';p.write_text(configuration(text));after=options(p)
            self.assertEqual({k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)},{'ITER','OUTPUT_FILES'})
            self.assertEqual(after['ITER'],'1');self.assertEqual(after['CFL_NUMBER'],'200.0')
            self.assertEqual(after['LINEAR_SOLVER_ITER'],'200');self.assertEqual(after['LINEAR_SOLVER_ERROR'],'1E-6')
        with self.assertRaises(ValueError):configuration(text+'\nOUTPUT_FILES= (RESTART)\n')

    def test_norm_reconciliation_and_alternative_region_meanings(self):
        values=np.array([1.,3.]);masks={'small':np.array([True,False]),'large':np.array([False,True])}
        raw=residual_summary(values,float(np.log10(np.sqrt(5))),masks)
        self.assertAlmostEqual(raw['regions']['large']['squared_residual_share'],.9)
        with self.assertRaises(ValueError):residual_summary(values,0,masks)
        alt=norms(values,np.array([1.,3.]),masks)
        self.assertAlmostEqual(alt['per_area_point']['regions']['large'],.5)
        self.assertAlmostEqual(alt['per_area_area_weighted']['regions']['large'],.75)
