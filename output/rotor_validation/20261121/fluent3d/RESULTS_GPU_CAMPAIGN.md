# Fluent GPU campaign: results (2026-11-22 to 23)

Solver setup:
- 3D sliding mesh, SST k-ω, 2° steps, 15 iterations per step, GPU solver.
- Settled when the last-3 vs previous-3 revolution means of Cp differ by ≤ 0.01 (cap 8 revolutions).
- Data: `runs/*/status.json`, `queue_e.log`.

## Designs (U = 6 m/s)

| Design | TSR | Revolutions | Fluent Cp (last 3) | Fluent ripple ΔCq | QBlade v2 Cp | QBlade − Fluent |
| --- | --- | --- | --- | --- | --- | --- |
| baseline | 1.25 | 7 | −0.008 | 0.031 | +0.004 | +0.012 |
| C02 | 1.25 | 8 | −0.129 | 0.027 | −0.209 | −0.080 |
| C08 | 1.25 | 7 | +0.047 | 0.133 | +0.015 | −0.032 |
| baseline | 1.5 | 7 | −0.049 | 0.021 | −0.072 | −0.023 |
| C02 | 1.5 | 7 | −0.224 | 0.024 | −0.334 | −0.110 |
| C08 | 1.5 | 7 | +0.018 | 0.124 | +0.045 | +0.027 |

- All runs settled.
- **Ranking:** C08 > baseline > C02 in both tools at both TSRs (Kendall τ = 1 at each TSR).
- **Cp difference between the tools:** RMS 0.050 at TSR 1.25 and 0.067 at TSR 1.5.

## Cheng check (TSR 1.46, mesh B 6 mm, GPU)
- Settled, Cp per revolution 4–7: −0.119, −0.112, −0.116, −0.124 (last-3 mean −0.117).
- **Measured: +0.105.** The difference is 0.22.

**Sign and geometry check** (`geometry/sign_check/result.json`, preregistered in `geometry/PREREGISTRATION_SIGN.md`):
- All 4 imported blades have their leading edge facing the direction of motion.
- Still-air power is −23.4 W, i.e. braking, as required.
- Reading per the preregistered table: **no sign error.** The negative Cheng Cp is a physics or numerics disagreement (transition, mesh, time step, settling), not a sign.

## What this means
- **Fluent in this setup does not reproduce Cheng's measured rotor.** Its absolute Cp is not trusted.
- **QBlade with unchanged settings is closer** to Cheng at TSR 1.14–1.46 (within 0.02; see `../../20261123/qblade_calibration/REPORT.md`).
- **The two tools agree on the design ranking** at both TSRs. They differ in absolute Cp by 0.05–0.07 RMS.

Scope: geometric and solver checks only; no validated CFD.
