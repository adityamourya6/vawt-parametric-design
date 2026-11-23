"""Unit tests for aero/bo_blades.py (per-blade-count multi-objective BO, plans/SCREEN_AND_CONFIRM.md A9-A11).

No QBlade: a synthetic evaluator with a known optimum per blade count and a fast stand-in geometry gate
(outer radius = guide radius + 10 mm, so large-radius corners are rejected like the real gate).
"""
import json
import math
import shutil
import tempfile
import unittest
from pathlib import Path

import numpy as np
from scipy.stats import qmc

from aero import bo_blades as bo
from aero import distributed as dist

TARGET = {2: (.6, .7), 3: (.4, .5), 4: (.3, .3)}          # (u_chord, u_twist) of the Cp optimum per blade count
BEST = {2: .05, 3: .03, 4: .01}                           # its Cp


def fake_radius(params):
    return params['guide_radius_mm']+10.


def fake_gate(space, params, name):
    r = fake_radius(params)
    if r > space.radius_limit_mm:
        return None, f'outer_radius {r:.3f} mm > limit {space.radius_limit_mm:.3f} mm (sampled)'
    return {'reference_geometry': {'radius_m': r/1000}}, 'ok'


def synth(geometry, params, ripple_valid=None):
    nb = params['blade_count']
    u = bo.space(nb).encode(params)
    a, b = TARGET[nb]
    cp = .05*math.exp(-6*((u[3]-a)**2+(u[1]-b)**2))-.02*(nb-2)
    rip = .15+.1*(u[3]-.2)**2+.05*abs(u[0]-.5)
    rv = (u[2] > .1) if ripple_valid is None else ripple_valid(nb, u)
    return {'objective': cp, 'ripple_dcq': rip, 'valid': True, 'ripple_valid': bool(rv),
            'details': {'r_ref_m': geometry['reference_geometry']['radius_m'], 'synthetic': True}}


def evaluate_round(evaluator=synth):
    for k in range(bo.config()['workers']):
        for f in bo.manifests():
            m = json.loads(f.read_text())
            dist.run_slice(m, k, bo.results_dir(m)/f'w{k}', {'label': f'w{k}'}, evaluator=evaluator, gate=fake_gate)


class BOBladesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.saved = (bo.RUN, bo.GATE, bo.CAP, bo.PATIENCE)
        bo.RUN, bo.GATE = self.tmp/'bo', fake_gate

    def tearDown(self):
        bo.RUN, bo.GATE, bo.CAP, bo.PATIENCE = self.saved
        shutil.rmtree(self.tmp, ignore_errors=True)

    def init_and_evaluate(self, n=16, evaluator=synth):
        bo.init(workers=2, n=n, evaluator='synthetic')
        evaluate_round(evaluator)
        rows, complete = bo.all_rows()
        self.assertTrue(complete)
        return rows

    # --- initial dataset -------------------------------------------------------------------------------------------
    def test_init_has_n_per_blade_count_unique_and_in_bounds(self):
        self.assertEqual(bo.init(workers=2, n=16, evaluator='synthetic'), 48)
        m = json.loads(bo.manifests()[0].read_text())
        ids = [d['id'] for d in m['designs']]
        self.assertEqual(len(ids), len(set(ids)))
        for nb in bo.BLADES:
            mine = [d for d in m['designs'] if d['params']['blade_count'] == nb]
            self.assertEqual(len(mine), 16)
        sp = bo.space(2)
        for d in m['designs']:
            for k, (lo, hi) in zip(('guide_radius_mm', 'total_twist_deg', 'twist_distribution', 'chord_scale',
                                    'thickness_ratio_multiplier'), sp.bounds):
                self.assertTrue(lo <= d['params'][k] <= hi)
            self.assertTrue(all(0 <= x <= 1 for x in d['u']))
        self.assertEqual({d['worker'] for d in m['designs']}, {0, 1})

    def test_init_refuses_a_second_time(self):
        bo.init(workers=2, n=8, evaluator='synthetic')
        with self.assertRaises(SystemExit):
            bo.init(workers=2, n=8, evaluator='synthetic')

    def test_init_each_blade_count_is_space_filling(self):
        bo.init(workers=2, n=16, evaluator='synthetic')
        m = json.loads(bo.manifests()[0].read_text())
        for nb in bo.BLADES:
            U = np.array([d['u'] for d in m['designs'] if d['params']['blade_count'] == nb])
            self.assertEqual(U.shape, (16, 5))
            self.assertLess(qmc.discrepancy(U), .05)

    # --- scores, readiness, EI --------------------------------------------------------------------------------------
    def rows_by_hand(self):
        base = {'feasible': True, 'valid': True, 'round': 0, 'details': {'r_ref_m': .13}}
        p = dict(bo.space(2).decode(np.full(5, .5)))
        return [dict(base, params=dict(p, guide_radius_mm=115.+i), objective=cp, ripple_dcq=rip, ripple_valid=rv)
                for i, (cp, rip, rv) in enumerate([(0., .30, True), (.10, .20, False), (.05, .10, True)])]

    def test_weighted_score_uses_the_stated_normalisation(self):
        b = bo.Blade(2, self.rows_by_hand())
        self.assertAlmostEqual(b.cr[0], 0.); self.assertAlmostEqual(b.cr[1], .10)
        self.assertAlmostEqual(b.rr[0], .30); self.assertAlmostEqual(b.rr[1], .20)
        self.assertAlmostEqual(b.score_obs(1.), 1.0)                       # power: best Cp, any valid design
        # ripple-weighted scores use ripple-valid designs only (or fall back when fewer than 3 exist)
        self.assertEqual(len(b.rv), 2)
        expect = max(.2*c/.1+.8*(.3-r)/.2 for c, r in [(0., .3), (.1, .2), (.05, .1)])   # fallback: < 3 ripple-valid
        self.assertAlmostEqual(b.score_obs(.2), expect)

    def test_power_search_is_ready_without_ripple_valid_designs(self):
        rows = self.init_and_evaluate(evaluator=lambda g, p: synth(g, p, ripple_valid=lambda nb, u: False))
        b = bo.Blade(3, rows)
        self.assertEqual(len(b.rv), 0)
        self.assertTrue(b.ready(1.))
        self.assertTrue(b.ready(.5))          # A10b: the ripple model learns from all valid designs

    def test_expected_improvement_properties(self):
        self.assertAlmostEqual(float(bo.ei(np.array([1.]), np.array([1e-15]), 1.)[0]), 0., places=9)
        a = bo.ei(np.array([0., .5, 1.]), np.full(3, .1), .5)
        self.assertTrue(np.all(np.diff(a) > 0) and np.all(a >= 0))
        self.assertGreater(float(bo.ei(np.array([.5]), np.array([.2]), .5)[0]), float(bo.ei(np.array([.5]), np.array([.1]), .5)[0]))

    # --- proposals -------------------------------------------------------------------------------------------------
    def test_round_has_one_design_per_search_and_respects_blade_count_and_gate(self):
        rows = self.init_and_evaluate()
        state = {'round': 0, 'searches': {}}
        designs, report = bo.propose_round(rows, state, bo.config(), 1)
        self.assertEqual(len(designs), 9, report)
        self.assertEqual(sorted(d['search'] for d in designs),
                         sorted(f'N{n}_{w}' for n in bo.BLADES for w in bo.WEIGHTS))
        taken = {n: np.array([bo.space(n).encode(r['params']) for r in rows if r['params']['blade_count'] == n]) for n in bo.BLADES}
        for d in designs:
            n = int(d['search'][1])
            self.assertEqual(d['params']['blade_count'], n)
            self.assertIsNotNone(fake_gate(bo.space(n), d['params'], 'x')[0])
            self.assertGreaterEqual(np.min(np.linalg.norm(taken[n]-np.array(d['u']), axis=1)), bo.MIN_DIST-1e-9)
            self.assertGreaterEqual(d['ei_cp_equiv'], 0.)
        for n in bo.BLADES:                                               # proposals within a round are spread out
            U = np.array([d['u'] for d in designs if d['params']['blade_count'] == n])
            self.assertGreaterEqual(min(np.linalg.norm(U[i]-U[j]) for i in range(3) for j in range(i+1, 3)), bo.MIN_DIST-1e-9)

    def test_stopped_searches_give_their_slots_to_active_ones(self):
        rows = self.init_and_evaluate()
        state = {'round': 0, 'searches': {f'N{n}_{w}': {'status': 'stopped', 'rounds': 3}
                                         for n in (2, 3) for w in bo.WEIGHTS}}
        designs, _ = bo.propose_round(rows, state, bo.config(), 1)
        self.assertEqual(len(designs), 9)
        self.assertTrue(all(d['params']['blade_count'] == 4 for d in designs))
        self.assertEqual(sorted({d['search'] for d in designs}), sorted(f'N4_{w}' for w in bo.WEIGHTS))
        self.assertEqual(state['searches']['N4_power']['rounds'], 1)        # extra slots do not count as extra rounds

    def test_cap_stops_a_search(self):
        rows = self.init_and_evaluate()
        state = {'round': 0, 'searches': {'N2_power': {'status': 'active', 'rounds': bo.CAP}}}
        designs, _ = bo.propose_round(rows, state, bo.config(), 1)
        self.assertEqual(state['searches']['N2_power']['status'], 'stopped')
        self.assertIn('cap', state['searches']['N2_power']['stop_reason'])
        self.assertNotIn('N2_power', {d['search'] for d in designs})

    def test_converged_search_stops_only_when_stalled_and_ei_small(self):
        flat = lambda g, p: dict(synth(g, p), objective=.01, ripple_dcq=.15)        # nothing to gain anywhere
        bo.PATIENCE = 2
        rows = self.init_and_evaluate(evaluator=flat)
        state = {'round': 0, 'searches': {}}
        cfg = bo.config()
        for rnd in range(1, 6):
            designs, _ = bo.propose_round(rows, state, cfg, rnd)
            if designs:
                bo.write_manifest(rnd, designs, cfg, 'test')
                evaluate_round(flat)
                rows, _ = bo.all_rows()
        stopped = {k: v for k, v in state['searches'].items() if v['status'] == 'stopped'}
        self.assertTrue(stopped)
        for v in stopped.values():
            self.assertIn('converged', v['stop_reason'])
            self.assertGreater(v['rounds'], bo.PATIENCE-1)

    def test_few_ripple_valid_designs_still_allow_ripple_searches(self):
        rv = lambda nb, u: nb < 4 or u[2] > .93                               # like the real 4-blade data
        rows = self.init_and_evaluate(evaluator=lambda g, p: synth(g, p, ripple_valid=rv))
        self.assertLess(len(bo.Blade(4, rows).rv), 3)
        state = {'round': 0, 'searches': {}}
        designs, report = bo.propose_round(rows, state, bo.config(), 1)
        self.assertIn('N4_ripple', {d['search'] for d in designs}, report)
        self.assertIn('N4_power', {d['search'] for d in designs})

    # --- end to end ------------------------------------------------------------------------------------------------
    def test_end_to_end_finds_each_blade_counts_known_optimum_and_stops(self):
        bo.CAP, bo.PATIENCE = 8, 3
        bo.init(workers=2, n=16, evaluator='synthetic')
        for _ in range(12):
            evaluate_round()
            if bo.step() == 'done':
                break
        self.assertTrue((bo.RUN/'done.json').exists())
        rows, _ = bo.all_rows()
        for nb in bo.BLADES:
            best = max(r['objective'] for r in rows if r['params']['blade_count'] == nb and r['valid'])
            self.assertGreater(best, BEST[nb]-.003, f'N={nb}')
        state = json.loads((bo.RUN/'state.json').read_text())
        self.assertTrue(all(v['status'] in ('stopped', 'not run') for v in state['searches'].values()))


if __name__ == '__main__':
    unittest.main()
