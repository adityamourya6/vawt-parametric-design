import csv
import json
import math
import tempfile
import unittest
from pathlib import Path

from aero import rvat_qblade as rq

RESULTS = rq.OUTPUT/'results.json'


class RvatQBladeTests(unittest.TestCase):
    def test_case_files_encode_preregistered_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = rq.write_case(Path(tmp)/'c', 1.9, dynstall='oye')
            trb = (Path(tmp)/'c'/'rvat.trb').read_text()
            sim = (Path(tmp)/'c'/'rvat.sim').read_text()
            bld = (Path(tmp)/'c'/'rvat.bld').read_text()
        def value(text, key):
            return next(line.split()[0] for line in text.splitlines() if f' {key} ' in f' {line} ' and line.split()[0] != key)
        self.assertEqual(value(trb, 'TURBTYPE'), '1')
        self.assertEqual(value(trb, 'WAKETYPE'), '0')
        self.assertEqual(value(trb, 'DYNSTALLTYPE'), '1')
        self.assertEqual(value(trb, 'TOWERDRAG'), '0')
        self.assertEqual(value(sim, 'PRESCRIBETYPE'), '1')
        self.assertAlmostEqual(float(value(sim, 'DENSITYAIR')), 1000.)
        self.assertAlmostEqual(float(value(sim, 'VISCOSITYAIR')), 1e-6)
        self.assertAlmostEqual(float(value(sim, 'RPMPRESCRIBED')), 1.9*1/.5*60/(2*math.pi), places=5)
        self.assertEqual(case['steps'], 12*72)
        rows = [[float(x) for x in line.split()[:7]] for line in bld.splitlines()[6:]]
        self.assertEqual(rows, [[0., .14, .5, 0., 0., 0., .5], [1., .14, .5, 0., 0., 0., .5]])

    def test_window_means_uses_full_revolutions_and_rotor_area(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder/'case.json').write_text(json.dumps({'speed_m_s': 1., 'steps_per_rev': 2}))
            with (folder/'history.csv').open('w', newline='') as f:
                w = csv.writer(f); w.writerow(rq.KEEP.values())
                for i in range(12):
                    w.writerow([i, 0, 0, 500. if i >= 6 else 250., 1., 3])
            m = rq.window_means(folder)
        self.assertAlmostEqual(m['cp_last3'], 1.)
        self.assertAlmostEqual(m['cp_prev3'], .5)

    @unittest.skipUnless(RESULTS.exists(), 'campaign not archived')
    def test_archived_gates_recompute(self):
        archived = json.loads(RESULTS.read_text())
        self.assertEqual(rq.evaluate()['gates'], archived['gates'])

    @unittest.skipUnless((rq.OUTPUT_U06/'results.json').exists(), 'u0.6 campaign not archived')
    def test_archived_u06_gates_recompute(self):
        archived = json.loads((rq.OUTPUT_U06/'results.json').read_text())
        self.assertEqual(rq.evaluate_u06()['gates'], archived['gates'])
        self.assertEqual(archived['speed_m_s'], .6)
        self.assertEqual(archived['revolutions'], 24)


if __name__ == '__main__':
    unittest.main()
