# Result: Cheng rotor, TSR 1.46, mesh B (amendments B and C)

**Label:** short check, 3 revolutions, not settle-rule verified (amendment C).

**Mesh B set-up:** 6 mm blade surface, 1.0 mm × 6 prism layers, 2° steps, 15 iterations every step with no residual stop.

| Revolution | 1 | 2 | 3 |
| --- | --- | --- | --- |
| Cp | −0.027 | −0.136 | **−0.166** |
| Torque ripple ΔCq | 0.580 (start-up) | 0.122 | 0.091 |

- **Ripple:** computed from `torque.out` as (Q_max − Q_min)/(0.5 ρ U² · 2RH · R). The run itself does not report it, because this run predates that code.
- **Measured (Cheng et al. 2017):** Cp = +0.105.
- **First mesh, for comparison:** −0.108 (mean of revolutions 4–6).

## Gate (amendment C)
- **Without mesh uncertainty:** |−0.166 − 0.105| = 0.271, against a 0.04 limit. **Fail.**
- **With mesh uncertainty:**
  - uncertainty = |Cp_B − Cp_first mesh| = |−0.166 + 0.108| = 0.058, so the limit is 0.098;
  - 0.271 is above 0.098. **Fail.**

## Reading
- **The finer mesh did not fix the sign.** Cp is still falling from revolution to revolution, so the 3-revolution value is not settled. Its trend is away from the measured value, not towards it.
- **Ruled out:** rotation direction against blade orientation (`../geometry/ROTATION_SIGN_CHECK.md`).
  - The saved-case axis was confirmed independently by an external review (+y, +63.41 rad/s, torque about +y). It is not yet confirmed by our own read; the GPU test records it.
- **Consequence (amendment C):** the design runs are labelled **"3D CFD, not validated"**. Their absolute Cp is not evidence of real performance.
- **Scope:** one CFD set-up compared with one measured point.
