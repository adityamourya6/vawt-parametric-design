"""Unit tests for aero/bo_settle.py (A17, A17b, A17c): selection, window replay, re-settle rule and ranking check."""
import csv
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


def study(i, nb, r24, r48, s48, r96, s96, role='random'):
    return {'id': f'x{nb}{i}', 'role': role, 'blade_count': nb, 'valid_96': True, 'ripple_dcq_24': r24,
            'checks': {'24': {'ripple_dcq': r24, 'settled': False}, '48': {'ripple_dcq': r48, 'settled': s48},
                       '96': {'ripple_dcq': r96, 'settled': s96}}, 'trajectory': {}}


class SettleTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.saved = bs.OUT, bo.RUN
        bs.OUT, bo.RUN = self.tmp/'settle', self.tmp
        # per blade count: 15 unsettled designs with a clear order, 4 settled, 1 invalid
        self.rows = []
        for nb in bo.BLADES:
            for i in range(15):
                self.rows.append(row(i, nb, cp=.01*i, rip=.30-.01*i))          # i=14: best power and lowest ripple
            for i in range(15, 19):
                self.rows.append(row(i, nb, cp=-.02, rip=.25, rv=True))
            self.rows.append(row(19, nb, cp=None, rip=None, valid=False))

    def tearDown(self):
        bs.OUT, bo.RUN = self.saved
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_selection_ten_unsettled_plus_two_controls(self):
        picks = bs.select(self.rows)
        again = bs.select(self.rows)
        for nb, v in picks.items():
            ids = [r['id'] for r, _ in v]
            self.assertEqual(ids, [r['id'] for r, _ in again[nb]])             # fixed seed
            self.assertEqual(len(ids), len(set(ids)))
            roles = [role for _, role in v]
            self.assertEqual(roles.count('control'), 2)
            self.assertEqual(len(roles)-2, 10)
            self.assertIn(f'd{nb}014', ids)                                   # best on both scores is promising
            for r, role in v:
                self.assertTrue(r['valid'])
                self.assertEqual(bool(r['ripple_valid']), role == 'control')

    def test_trajectory_windows(self):
        f = self.tmp/'case'
        f.mkdir()
        n = 4
        json.dump({'rho_kg_m3': 1., 'area_m2': 1., 'speed_m_s': 1., 'steps_per_rev': n, 'tsr': 1.},
                  (f/'case.json').open('w'))
        amp = [1.]*6 + [2.]*6                                                  # 12 revolutions, swing jumps at 6
        with (f/'history.csv').open('w', newline='') as h:
            w = csv.writer(h)
            w.writerow(['power_W'])
            for a in amp:
                for k in range(n):
                    w.writerow([.5*a*(k == 0)])                               # cp = a on one step, 0 elsewhere
        tr = bs.trajectory(f)
        self.assertEqual([e for e, _, _ in tr], [3, 6, 9, 12])
        self.assertAlmostEqual(tr[1][1], 1.)
        self.assertAlmostEqual(tr[2][2], 1.)                                   # 100% change at the jump
        self.assertAlmostEqual(tr[3][2], 0.)
        c = bs.summarise({'1.0': tr})
        self.assertNotIn(48, c)

    def test_resettle_rule(self):
        self.assertEqual(bs.resettled(study(0, 2, .2, .15, True, .14, True)), (.15, True, 48))
        self.assertEqual(bs.resettled(study(0, 2, .2, .15, False, .14, True)), (.14, True, 96))
        self.assertEqual(bs.resettled(study(0, 2, .2, .15, False, .14, False)), (.14, False, 96))
        self.assertIsNone(bs.resettled(dict(study(0, 2, .2, .15, True, .14, True), valid_96=False)))

    def test_apply_replaces_ripple_only(self):
        bs.OUT.mkdir(parents=True)
        (bs.OUT/'d2014.json').write_text(json.dumps(study(0, 2, .16, .111, True, .11, True)))
        out = {r['id']: r for r in bs.apply(self.rows)}
        self.assertAlmostEqual(out['d2014']['ripple_dcq'], .111)
        self.assertTrue(out['d2014']['ripple_valid'])
        self.assertAlmostEqual(out['d2014']['objective'], .14)                 # Cp stays the 24-revolution value
        self.assertFalse(out['d2013']['ripple_valid'])

    def test_settle_gate_off_counts_unsettled_designs(self):
        b = bo.Blade(2, self.rows)
        best = bs._score(b, next(r for r in self.rows if r['id'] == 'd2014'), .2)   # unsettled, best on both
        saved = bo.SETTLE_GATE
        try:
            bo.SETTLE_GATE = False
            self.assertAlmostEqual(b.score_obs(.2), best)
            bo.SETTLE_GATE = True
            self.assertLess(b.score_obs(.2), best)                             # gate on: settled designs only
        finally:
            bo.SETTLE_GATE = saved

    def test_reopen_sets_active_and_minimum_rounds(self):
        (bo.RUN/'state.json').write_text(json.dumps({'searches': {'N4_ripple': {'status': 'stopped', 'rounds': 9,
                                                                               'stop_reason': 'converged'}}}))
        s = bo.reopen('N4_ripple', 'test')
        self.assertEqual(s['status'], 'active')
        self.assertEqual(s['reopened_at'], 9)
        self.assertEqual(s['previous_stop'], 'converged')

    def test_report_ranking_check(self):
        bs.OUT.mkdir(parents=True)
        for i, (a, b) in enumerate([(.1, .11), (.2, .19), (.3, .33), (.4, .38)]):          # order kept
            (bs.OUT/f'x2{i}.json').write_text(json.dumps(study(i, 2, a, b, True, b, True)))
        for i, (a, b) in enumerate([(.1, .4), (.2, .3), (.3, .2), (.4, .1)]):              # order reversed
            (bs.OUT/f'x3{i}.json').write_text(json.dumps(study(i, 3, a, b, False, b, False)))
        res = bs.report(plot=False)
        self.assertAlmostEqual(res['per_blades'][2]['rho_24_48'], 1.0)
        self.assertAlmostEqual(res['per_blades'][3]['rho_24_48'], -1.0)
        self.assertEqual(res['per_blades'][2]['settled_at_48'], 4)
        self.assertEqual(res['ranking_verdict'], 'does not hold')


if __name__ == '__main__':
    unittest.main()
