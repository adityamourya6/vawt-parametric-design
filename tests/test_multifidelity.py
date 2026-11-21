import unittest

import numpy as np
from scipy.stats import qmc

from aero import multifidelity as mf


def f_lo(X):
    return np.exp(-4*np.sum((X-.4)**2, axis=1))


def f_hi(X):
    """Truth = scaled low fidelity plus a smooth design-dependent bias that moves the optimum."""
    return .8*f_lo(X)+.25*X[:, 0]-.1


class TwoFidelityTests(unittest.TestCase):
    def setUp(self):
        self.X_lo = qmc.Sobol(2, seed=0).random(64)
        self.y_lo = f_lo(self.X_lo)
        self.X_hi = qmc.Sobol(2, seed=1).random(12)
        self.y_hi = f_hi(self.X_hi)

    def test_correction_beats_low_fidelity_on_held_out(self):
        tf = mf.TwoFidelity(self.X_lo, self.y_lo, self.X_hi, self.y_hi)
        Xt = qmc.Sobol(2, seed=5).random(128)
        err_c = np.sqrt(np.mean((tf.predict(Xt)-f_hi(Xt))**2))
        err_l = np.sqrt(np.mean((f_lo(Xt)-f_hi(Xt))**2))
        self.assertLess(err_c, .3*err_l)
        self.assertAlmostEqual(tf.rho, .8, delta=.2)

    def test_loo_reports_benefit(self):
        r = mf.loo_check(self.X_lo, self.y_lo, self.X_hi, self.y_hi)
        self.assertTrue(r['correction_helps'])
        self.assertEqual(r['n_hi'], 12)


class BatchTests(unittest.TestCase):
    def test_batch_is_spread_out(self):
        X = qmc.Sobol(2, seed=2).random(16)
        out = mf.propose_batch(X, f_lo(X), q=3, dim=2, seed=0)
        U = np.array([o['u'] for o in out])
        self.assertEqual(U.shape, (3, 2))
        d = min(np.linalg.norm(U[i]-U[j]) for i in range(3) for j in range(i+1, 3))
        self.assertGreater(d, 1e-3)

    def test_high_fidelity_selection_distinct(self):
        X_lo = qmc.Sobol(2, seed=0).random(32)
        X_hi = qmc.Sobol(2, seed=1).random(6)
        tf = mf.TwoFidelity(X_lo, f_lo(X_lo), X_hi, f_hi(X_hi))
        C = qmc.Sobol(2, seed=3).random(256)
        idx = mf.select_high_fidelity(tf, C, 4)
        self.assertEqual(len(set(idx)), 4)


if __name__ == '__main__':
    unittest.main()
