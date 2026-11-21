# Diagnostics: which QBlade setting drives the TSR-shape error on the helical benchmark

**This is a diagnostic, not part of the preregistered test.** It does not change the preregistered gates or verdict (`../PREREGISTRATION.md`). It was written after the first XFOIL-route points were seen: QBlade over-predicted at TSR 0.90–1.46 (0.20–0.32 against a measured 0.01–0.10) and collapsed at TSR 2.3 (−0.40, not periodic). Any setting it singles out must be retested under a **new** preregistration, never adopted silently.

## Design
- Same rotor, route X polar, U = 9.12 m/s, 24 revolutions. Run on the AMD iGPU (device 1), which agrees with the RTX 3060 to 1e-6.
- **Two TSRs:** 1.14 (largest over-prediction) and 2.30 (collapse).
- **One factor changed at a time** from the preregistered baseline (OYE, 2-point on, 5° step, 20 panels):
  1. **2-point flow-curvature correction off**
  2. **dynamic stall off**
  3. **finer time step,** 2.5°
  4. **more panels,** 40
- Output: Cp against the baseline at each TSR. A factor is called "dominant" if it moves Cp by more than half of the baseline-to-measurement gap at either TSR. That is a labelled, post-hoc diagnostic threshold.
