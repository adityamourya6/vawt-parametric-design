import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from aero import optimisation as op


def fake_gate(space, params, name):
    """Fast stand-in for the geometry gate: an infeasible corner like the envelope limit."""
    if params['guide_radius_mm'] > 127. and params['chord_scale'] > 1.1:
        return None, 'outer_radius (fake)'
    return {'fake': True}, 'ok'


class SpaceTests(unittest.TestCase):
    def test_roundtrip_and_bounds(self):
        s = op.Space()
        self.assertEqual(s.dim, 6)
        base = {'guide_radius_mm': 127.5, 'total_twist_deg': 123., 'twist_distribution': 0., 'chord_scale': 1.,
                'thickness_ratio_multiplier': 1., 'blade_count': 3}
        back = s.decode(s.encode(base))
        for k in op.CONTINUOUS:
            self.assertAlmostEqual(back[k], base[k], places=9)
        self.assertEqual(back['blade_count'], 3)
        lo, hi = s.decode(np.zeros(6)), s.decode(np.ones(6))
        self.assertEqual((lo['guide_radius_mm'], hi['guide_radius_mm']), (110., 130.))
        self.assertEqual((lo['blade_count'], hi['blade_count']), (2, 4))

    def test_real_geometry_gate(self):
        s = op.Space()
        base = s.decode(s.encode({'guide_radius_mm': 127.5, 'total_twist_deg': 123., 'twist_distribution': 0.,
                                  'chord_scale': 1., 'thickness_ratio_multiplier': 1., 'blade_count': 3}))
        g, reason = op.geometry_gate(s, base, 'gate_base')
        self.assertIsNotNone(g, reason)
        self.assertAlmostEqual(g['reference_geometry']['radius_m'], .134, places=6)
        big = dict(base, guide_radius_mm=130., chord_scale=1.2, thickness_ratio_multiplier=1.2)
        g, reason = op.geometry_gate(s, big, 'gate_big')
        self.assertIsNone(g)
        self.assertIn('outer_radius', reason)


class LoopTests(unittest.TestCase):
    def test_bo_finds_standin_optimum_and_respects_infeasibility(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows = op.optimise(op.standin_evaluator, Path(tmp)/'log.jsonl', budget=30, seed=1, gate=fake_gate,
                               evaluator_id='standin')
            self.assertEqual(len(rows), 30)
            best = op.best(rows)
            self.assertGreater(best['objective'], .85)
            # Learning: proposals from the model beat the initial space-filling sample on average.
            init = [r['objective'] for r in rows if r['phase'] == 'initial' and r['valid']]
            bayes = [r['objective'] for r in rows if r['phase'] == 'bayes' and r['valid']]
            self.assertGreater(np.mean(bayes), 2*np.mean(init))
            # Infeasible points are recorded, never evaluated.
            for r in rows:
                if not r['feasible']:
                    self.assertIsNone(r['objective'])
                    self.assertEqual(fake_gate(None, r['params'], '')[0], None)

    def test_resume_appends_without_changing_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'log.jsonl'
            first = op.optimise(op.standin_evaluator, path, budget=14, seed=2, gate=fake_gate)
            snapshot = path.read_text()
            rows = op.optimise(op.standin_evaluator, path, budget=17, seed=2, gate=fake_gate)
            self.assertEqual(len(rows), 17)
            self.assertTrue(path.read_text().startswith(snapshot))
            self.assertEqual([r['index'] for r in rows], list(range(17)))

    def test_evaluator_errors_are_logged_not_fatal(self):
        def broken(geometry, params):
            raise RuntimeError('solver crashed')
        with tempfile.TemporaryDirectory() as tmp:
            rows = op.optimise(broken, Path(tmp)/'log.jsonl', budget=3, gate=fake_gate)
        self.assertTrue(all(not r['valid'] for r in rows))
        self.assertIn('solver crashed', json.dumps(rows))


if __name__ == '__main__':
    unittest.main()
