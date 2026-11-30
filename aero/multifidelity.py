"""Batch proposals and a two-fidelity surrogate for the optimiser.

Two-fidelity model (autoregressive, Kennedy & O'Hagan 2000 form):
    y_hi(x) = rho * f_lo(x) + delta(x)
f_lo is a GP on all low-fidelity results (QBlade); delta is a GP on the residuals at the few high-fidelity
points (CFD); rho is fitted by least squares. Prediction variance: rho^2 var_lo + var_delta.
The correction is only trustworthy if leave-one-out cross-validation on the high-fidelity points beats the
uncorrected low-fidelity prediction; `loo_check` reports both, and the result must be read before use.

Batch proposals use the kriging-believer heuristic (Ginsbourger et al. 2010): after each proposal the GP mean
is appended as a fantasy observation, so the q designs in a batch spread out and can run on separate PCs.
"""
import numpy as np
from scipy.optimize import minimize
from scipy.stats import qmc

from aero import optimisation as op


class TwoFidelity:
    def __init__(self, X_lo, y_lo, X_hi, y_hi):
        self.lo = op._gp(np.asarray(X_lo), np.asarray(y_lo))
        X_hi, y_hi = np.asarray(X_hi), np.asarray(y_hi)
        m = self.lo.predict(X_hi)
        A = np.vstack([m, np.ones_like(m)]).T
        (self.rho, _), *_ = np.linalg.lstsq(A, y_hi, rcond=None)
        self.delta = op._gp(X_hi, y_hi-self.rho*m) if len(y_hi) >= 3 else None
        self.X_hi, self.y_hi = X_hi, y_hi

    def predict(self, Z, return_std=False):
        Z = np.atleast_2d(Z)
        mu_lo, sd_lo = self.lo.predict(Z, return_std=True)
        if self.delta is None:
            mu, var = self.rho*mu_lo, (self.rho*sd_lo)**2
        else:
            mu_d, sd_d = self.delta.predict(Z, return_std=True)
            mu, var = self.rho*mu_lo+mu_d, (self.rho*sd_lo)**2+sd_d**2
        return (mu, np.sqrt(var)) if return_std else mu


def loo_check(X_lo, y_lo, X_hi, y_hi):
    """Leave-one-out over high-fidelity points: RMS error of the corrected model vs the raw low-fidelity GP."""
    X_hi, y_hi = np.asarray(X_hi), np.asarray(y_hi)
    err_c, err_l = [], []
    lo = op._gp(np.asarray(X_lo), np.asarray(y_lo))
    for i in range(len(y_hi)):
        keep = np.arange(len(y_hi)) != i
        tf = TwoFidelity(X_lo, y_lo, X_hi[keep], y_hi[keep])
        err_c.append(float(tf.predict(X_hi[i:i+1])[0]-y_hi[i]))
        err_l.append(float(lo.predict(X_hi[i:i+1])[0]-y_hi[i]))
    rc, rl = float(np.sqrt(np.mean(np.square(err_c)))), float(np.sqrt(np.mean(np.square(err_l))))
    return {'rms_corrected': rc, 'rms_low_fidelity_only': rl, 'correction_helps': rc < rl, 'n_hi': len(y_hi)}


def _maximise(acq, dim, seed):
    cand = qmc.Sobol(dim, scramble=True, seed=seed).random(2048)
    scores = acq(cand)
    best_u, best_a = cand[np.argmax(scores)], scores.max()
    for s in cand[np.argsort(scores)[-5:]]:
        res = minimize(lambda z: -acq(z[None])[0], s, bounds=[(0, 1)]*dim, method='L-BFGS-B')
        if -res.fun > best_a:
            best_u, best_a = res.x, -res.fun
    return np.clip(best_u, 0, 1), float(best_a)


def propose_batch(X, y, q, dim, seed=0, model_factory=op._gp, feasibility=None):
    """q designs by kriging believer on expected improvement (times P(feasible) if given)."""
    X, y = np.asarray(X, float), np.asarray(y, float)
    out = []
    for j in range(q):
        gp = model_factory(X, y)
        best = y.max()

        def acq(Z):
            mu, sd = gp.predict(np.atleast_2d(Z), return_std=True)
            a = op.expected_improvement(mu, sd, best)
            return a*feasibility(np.atleast_2d(Z)) if feasibility else a
        u, a = _maximise(acq, dim, seed+j)
        out.append({'u': u, 'acquisition': a})
        X = np.vstack([X, u]); y = np.append(y, gp.predict(u[None])[0])     # fantasy = GP mean
    return out


def select_high_fidelity(model, candidates, k, kappa=2.):
    """Pick k designs for CFD: highest upper confidence bound, spread by greedy distance (no near-duplicates)."""
    C = np.asarray(candidates)
    mu, sd = model.predict(C, return_std=True)
    order = np.argsort(-(mu+kappa*sd))
    chosen = []
    for i in order:
        if all(np.linalg.norm(C[i]-C[j]) > .1 for j in chosen):
            chosen.append(i)
        if len(chosen) == k:
            break
    return [int(i) for i in chosen]
