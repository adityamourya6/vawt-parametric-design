# Amendment B (preregistered): inner-iteration sensitivity and decision-logic fix

Written while only the two control CFD cases were running. No target, design or inner-iteration CFD result had been seen. Prompted by an independent review of this branch, quoted in the session record.

## 1. Decision-logic fix (code bug, not a criterion change)
`PREREGISTRATION.md` states that if the numerical gates fail, the comparison is inconclusive. The first evaluator nevertheless set `qblade_usable_at_cR0p8` from the agreement gates alone, so two numerically unsettled simulations that happened to agree could have produced a pass. The fixed `decide()` returns:
- `inconclusive_numerics` whenever `numerics_pass` is false;
- otherwise `qblade_usable_at_cR0p8` or `qblade_not_usable_at_cR0p8`.

Unit tests cover all combinations.

## 2. Run-completion fix
A case now counts as complete only if all of these hold:
- SU2 exited with code 0;
- `done.json` exists (it is written only on success; failures write `failed.json`);
- the history has exactly one row per expected physical step, numbered 0 to n−1.

The final `restart_flow.dat` is kept locally (gitignored) after each run. The two control cases were launched with the earlier runner; their completion is judged by the new rule, which reads the exit code recorded in `done.json`.

## 3. Added gate N4: inner-iteration sensitivity
The review sampled 539 control time steps. Every one used all 20 inner iterations, and none reached the 1e-8 density residual target. That does not establish a torque error, but SU2 cannot serve as the reference until this is tested.
- **Case added:** `target_tsr1.5_inner40`, identical to `target_tsr1.5` except for 40 inner iterations instead of 20.
- **N4a:** |last-3-revolution mean Cp (40 iterations) − (20 iterations)| ≤ 0.01.
- **N4b:** RMS over the last revolution of the per-step Cp difference ≤ 10% of the 20-iteration case's last-revolution Cp peak-to-peak. This tests torque against azimuth, which matters for the ripple objective.
- `numerics_pass` now requires N1, N2, N3, N4a and N4b. This only makes the evaluation stricter.

## Unchanged
All cases, A1, A2 and N1–N3 definitions in `PREREGISTRATION.md`, and amendment A, are unchanged.

## Scope reminder
A pass here would still only cover 2D sectional behaviour at Re = 3.6e5. Ranking helical designs additionally requires showing that the evaluator preserves the **ordering of several actual helical designs**, using their recovered profiles at the operating Reynolds number (about 3e4 to 2e5).
