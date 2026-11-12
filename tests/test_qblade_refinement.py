import json
from pathlib import Path
import unittest
import numpy as np

ROOT=Path('output/qblade_refinement/20261111')


class RefinementTests(unittest.TestCase):
    def test_complete_archives_obey_pairing_momentum_and_torque_normalization(self):
        summary=json.loads((ROOT/'summary.json').read_text())
        self.assertEqual(len(summary['rows']),15)
        for row in summary['rows']:
            run=json.loads((ROOT/f"tsr_{row['tsr']:g}_n{row['azimuth_cells']}.json").read_text())
            cells=run['cells']; half=len(cells)//2
            self.assertEqual(len(cells),row['azimuth_cells'])
            self.assertEqual(run['status'],'completed_reference_experiment')
            wakes=[3.1*(1-2*c['induction']) for c in cells[:half]]
            for i,cell in enumerate(cells[half:]):
                self.assertAlmostEqual(cell['inlet_m_s'],wakes[half-1-i],places=12)
                self.assertAlmostEqual(cell['loading_reference_m_s'],np.mean(wakes),places=12)
            for cell in cells:
                if cell['status']=='residual_root':self.assertLess(abs(cell['residual']),1e-8)
                else:self.assertIn(cell['induction'],[.01,.99])
            torque=3*np.mean([c['torque_per_height_N'] for c in cells])*.16258
            cp=torque*(row['tsr']*3.1/.0483)/(.5*1.225*3.1**3*(2*.0483*.16258))
            self.assertAlmostEqual(cp,run['cp'],places=12)
            self.assertFalse(run['actual_design_eligible'])

    def test_numerical_screen_does_not_promote_aerodynamic_acceptance(self):
        summary=json.loads((ROOT/'summary.json').read_text())
        for tsr in [2.,2.5,3.]:
            rows=[r for r in summary['rows'] if r['tsr']==tsr]
            for prior,current in zip(rows,rows[1:]):
                change=100*abs(current['cp']-prior['cp'])/abs(current['cp'])
                self.assertAlmostEqual(change,current['successive_cp_change_percent'],places=12)
            passed=all(r['successive_cp_change_percent']<summary['successive_cp_screen_percent'] for r in rows[-2:])
            self.assertEqual(passed,rows[-1]['two_finest_steps_screen_passed'])
        self.assertFalse(summary['aerodynamic_validated'])
        self.assertFalse(summary['actual_design_eligible'])
