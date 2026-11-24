"""Unit tests for aero/bo_settle.py (A17): which hollow designs are re-run, and how the re-run is applied."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import numpy as np

from aero import bo_blades as bo
from aero import bo_settle as bs


def row(i, nb, cp, rip, rv=False, valid=True):
    sp = bo.space(nb)
    u = np.full(5, .1+.8*i/40)
    return {'id': f'd{nb}{i:03d}', 'params': sp.decode(u), 'feasible': True, 'valid': valid, 'objective': cp,
            'ripple_dcq': rip, 'ripple_valid': rv, 'round': 0, 'details': {'r_ref_m': .13}}


class SettleTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.saved = bs.OUT
        bs.OUT = self.tmp/'settle'
        # per blade count: 6 hollow designs with a clear order, 3 settled, 1 invalid
        self.rows = []
        for nb in bo.BLADES:
            for i in range(6):
                self.rows.append(row(i, nb, cp=.01*i, rip=.20-.01*i))          # i=5: best power and lowest ripple
            for i in range(6, 9):
                self.rows.append(row(i, nb, cp=-.02, rip=.25, rv=True))
            self.rows.append(row(9, nb, cp=None, rip=None, valid=False))

    def tearDown(self):
        bs.OUT = self.saved
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_only_hollow_valid_designs_are_selected(self):
        picks = bs.select(self.rows, k=3)
        for nb, v in picks.items():
            self.assertTrue(v)
            for r in v:
                self.assertTrue(r['valid'] and not r['ripple_valid'])

    def test_top_k_by_each_score_merged_without_duplicates(self):
        picks = bs.select(self.rows, k=3)
        for nb, v in picks.items():
            ids = [r['id'] for r in v]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertLessEqual(len(ids), 6)
            self.assertIn(f'd{nb}005', ids)                                   # best on both scores
            self.assertNotIn(f'd{nb}000', ids)                                # worst on both

    def test_apply_replaces_ripple_only(self):
        bs.OUT.mkdir(parents=True)
        (bs.OUT/'d2005.json').write_text(json.dumps({'id': 'd2005', 'ripple_dcq_48': .111, 'ripple_valid_48': True,
                                                     'valid_48': True, 'cp_48': .9}))
        (bs.OUT/'d3005.json').write_text(json.dumps({'id': 'd3005', 'ripple_dcq_48': None, 'valid_48': False}))
        out = {r['id']: r for r in bs.apply(self.rows)}
        self.assertAlmostEqual(out['d2005']['ripple_dcq'], .111)
        self.assertTrue(out['d2005']['ripple_valid'])
        self.assertAlmostEqual(out['d2005']['objective'], .05)                 # Cp stays the 24-revolution value
        self.assertFalse(out['d3005']['ripple_valid'])                          # a failed re-run changes nothing
        self.assertAlmostEqual(out['d3005']['ripple_dcq'], .15)


    def test_random_check_is_fixed_and_excludes_picks(self):
        picks = bs.select(self.rows, k=3)
        a, b = bs.random_check(self.rows, picks), bs.random_check(self.rows, picks)
        for nb in bo.BLADES:
            ids = [r['id'] for r in a[nb]]
            self.assertEqual(ids, [r['id'] for r in b[nb]])                   # same seed, same draw
            self.assertEqual(len(ids), 2)
            self.assertFalse(set(ids) & {r['id'] for r in picks[nb]})
            for r in a[nb]:
                self.assertTrue(r['valid'])

    def test_report_ranking_check(self):
        bs.OUT.mkdir(parents=True)
        saved = bo.RUN
        bo.RUN = self.tmp
        try:
            for i, (a, b) in enumerate([(.1, .11), (.2, .19), (.3, .33), (.4, .38)]):      # order kept
                (bs.OUT/f'x{i}.json').write_text(json.dumps({'id': f'x{i}', 'blade_count': 2, 'ripple_dcq_24': a,
                    'attempts': [{'revolutions': 48, 'valid': True, 'ripple_dcq': b, 'ripple_valid': True}]}))
            for i, (a, b) in enumerate([(.1, .4), (.2, .3), (.3, .2), (.4, .1)]):          # order reversed
                (bs.OUT/f'y{i}.json').write_text(json.dumps({'id': f'y{i}', 'blade_count': 3, 'ripple_dcq_24': a,
                    'attempts': [{'revolutions': 48, 'valid': True, 'ripple_dcq': b, 'ripple_valid': False}]}))
            res = bs.report()
        finally:
            bo.RUN = saved
        self.assertAlmostEqual(res['per_blades'][2]['rho'], 1.0)
        self.assertAlmostEqual(res['per_blades'][3]['rho'], -1.0)
        self.assertEqual(res['verdict'], 'does not hold')


if __name__ == '__main__':
    unittest.main()
