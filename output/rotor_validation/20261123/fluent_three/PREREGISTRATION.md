# Fluent proof-of-optimisation test: 3 screen picks vs the baseline (amendment A7)

- **Written:** 2026-11-23, before any of these runs.
- **User decision:** "just test 3 best one with highest power or torque, lowest ripple and balanced and compare it with baseline to check if they are better than baseline, by this we proved that we were actually able to optimise then we will start the actual optimisation by generating data in 3 pcs and apply bayesian on them".
- **This replaces, for now,** the 13-design Fluent list (A6.4, A6.6). That list is kept on record and is not run.

## The three designs (rules fixed here, applied to the 75 valid screen designs: 64 Sobol + 20 BO)
At a fixed tip speed ratio and wind speed, power and torque differ only by a constant factor, so "highest power" and "highest torque" pick the same design.

| Pick | Rule | Design | Blades | Screen mean Cp | Screen ripple ΔCq |
| --- | --- | --- | --- | --- | --- |
| **Power** | highest screen mean Cp | #1004 (`d0f2df9cefbd7`) | 2 | +0.0417 | 0.171 (not converged) |
| **Ripple** | lowest screen ripple among ripple-valid designs (A4) | #62 (`d71a1b8a7fac9`) | 3 | +0.0007 | 0.128 |
| **Balanced** | on the ripple-valid Pareto front, highest (Cp − Cp_min)/range + (ripple_max − ripple)/range, ranges over all 75 | #1019 (`d6183fccefdd9`) | 2 | +0.0413 | 0.148 |

#54 (ripple 0.129) is within the 5% ripple-convergence band of #62. The rule picks #62 on the recorded value.

## Fluent set-up: identical to the baseline runs
- Same pipeline as amendments C and E (`aero/fluent3d_queue.py` functions, reused unchanged):
  - sharp-TE domain from the 17-station sections;
  - Fluent Meshing at 6 mm blade size (7 then 8 mm only if over the cell cap, as before);
  - same prepare step;
  - GPU solver, SST k-ω, 2° steps, 15 iterations per step;
  - U = 6 m/s.
- **TSR 1.25 and 1.5,** the points where the baseline exists. All three designs run at 1.25 first, then at 1.5.
- **Settle rule** from revolution 6: |mean(last 3) − mean(previous 3)| ≤ 0.01, cap 8.
- **A run counts only if** it is finished with ≥ 6 revolutions and full torque samples.
- **Baseline reference** (`20261121/fluent3d/runs/doe1105base_tsr*_gpu`):

  | TSR | Cp (last 3) | Ripple ΔCq (last 3) |
  | --- | --- | --- |
  | 1.25 | −0.0081 | 0.0312 |
  | 1.5 | −0.0486 | 0.0209 |

## What counts as "better than the baseline" (fixed now)
- **Power:** better at a TSR if Fluent Cp ≥ baseline + 0.01. The 0.01 margin equals the settle tolerance; the baseline's last revolutions varied by less than 0.001.
  - **Optimisation shown in power** if the power pick (#1004) is better at both TSRs.
- **Ripple:** better at a TSR if Fluent ΔCq ≤ 0.9 × baseline (at least 10% lower; the baseline's revolution-to-revolution spread was ≤ 0.0008).
  - **Optimisation shown in ripple** if the ripple pick (#62) is better at both TSRs.
- **Balanced** (#1019) is shown better if it is better in power at both TSRs and not worse in ripple (ΔCq ≤ 1.1 × baseline) at both.
- **Anything else** is reported as "not shown". No threshold changes after the results.

## Known limits (stated now)
- **Plan section 4 is skipped by user decision.** Fluent has not passed a measured-rotor validation, and it misses Cheng's measured rotor by 0.22 in Cp.
  - A win here means "better than the baseline in our unvalidated CFD, same set-up". It does not prove a better physical rotor.
- **QBlade and Fluent ripple levels differ by about 4×.** QBlade's ripple ranking was reversed against Fluent at TSR 1.25 (`qblade_vs_fluent/REPORT.md`), so the ripple pick may well fail.
- **These are 3 designs at 2 TSRs**, a demonstration and not a statistical test.
- **Cost estimate:** about 7 revolutions × 0.12–0.23 h on the GPU (measured on the baseline runs) is about 1–1.6 h per run. 6 runs plus meshing and the video pass come to about 8–10 h.
