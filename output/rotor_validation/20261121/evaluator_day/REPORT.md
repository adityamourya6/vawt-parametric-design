# One-day evaluator qualification: verdict

Date: 2026-11-21. Preregistrations:
- [PREREGISTRATION.md](PREREGISTRATION.md) (`561f066`);
- low-spin amendment [PREREGISTRATION_LOWSPIN.md](PREREGISTRATION_LOWSPIN.md) (`c489b6e`), committed before any sweep result was read.

Code: `aero/evaluator_day.py`, `aero/dmst_sh.py`, `aero/curved_check.py`. Data:
- `qblade_table.json`, `qblade_crossval.json` (99 new QBlade runs plus 33 reused baselines);
- `dms_table.json`, `dms_crossval.json`;
- `curved_check/`.

## Verdict: **NOT QUALIFIED.** No fast evaluator passes on both measured rotors, in any range, directly or with a linear correction.

| Test | Rule | Result |
| --- | --- | --- |
| QBlade, full range, direct | Select on one rotor, pass the other's gates, both ways | **Fail** |
| QBlade, full range, correctable | Linear correction fitted on one rotor, RMS ≤ 0.04 on the other, both ways | **Fail** |
| QBlade, low spin (≤ 1.5), direct | Amendment S, gates S1–S3 | **Fail** |
| QBlade, low spin, correctable | Amendment S | **Fail** |
| Reformulated DMS (Ayati et al. 2019), 12 configurations | Same cross-validation | **Fail** (strict rule: no configuration valid on both rotors; lenient post-hoc best RMS 0.051 / 0.079) |
| Curved-blade consistency (unwrapped, 2-point off vs straight, 2-point on) | \|ΔCp\| ≤ 0.02 at every point | **Fail** (0.03–0.11; confounded by XFOIL gaps at Re 6e4 and 1e5) |

## RMS error of every QBlade configuration (power coefficient)
"–" = invalid on that rotor, because at least one point was not periodic.

| Configuration (polar, dynamic stall, 2-point) | Helical, full | H-rotor, full | Helical, low spin | H-rotor, low spin |
| --- | ---: | ---: | ---: | ---: |
| X, OYE, on | – | 0.059 | 0.217 | 0.059 |
| H, OYE, on | – | **0.029** | 0.133 | **0.029** |
| S, OYE, on | 0.291 | 0.098 | **0.015** | 0.098 |
| X, OYE, off | – | 0.130 | 0.297 | 0.130 |
| H, OYE, off | – | 0.079 | 0.225 | 0.079 |
| S, OYE, off | – | 0.059 | 0.075 | 0.059 |
| X, none, on | 0.365 | 0.116 | 0.037 | 0.116 |
| H, none, on | 0.665 | 0.218 | 0.160 | 0.218 |
| S, none, on | 0.689 | 0.268 | 0.235 | 0.268 |
| X, none, off | – | 0.064 | 0.089 | 0.064 |
| H, none, off | 0.080 | 0.161 | 0.077 | 0.161 |
| S, none, off | 0.160 | 0.213 | 0.172 | 0.213 |

## Findings
1. **Every configuration that fits one rotor misses the other.**
   - The low-spin best on the helical rotor (S, OYE, on: 0.015) gives 0.098 on the H-rotor.
   - The H-rotor best (H, OYE, on: 0.029) gives 0.133 on the helical rotor.
   - The smallest *worst-case* low-spin error is 0.075 (S, OYE, off). That is still about half the measured power at these speeds.
2. **The errors are not consistently correctable.** The linear corrections fitted on one rotor did not transfer; several best fits needed negative slopes (non-physical).
3. **What this means:** with existing airfoil data and its sub-models, QBlade cannot currently predict this class of rotor (crowded, Nc/2R 0.75–0.95, chord Re about 6e4–1e5) better than about 0.06–0.3 in power coefficient. That is larger than the differences between competing designs that the optimiser must resolve.
4. **The time-step confirmation (preregistered)** only downgrades a qualification. With no configuration qualified, it could not change the verdict, so it was not run, which saved about 1.5 hours.

## Scope and limits
- Two measured rotors, both read from published figures (exact vector extraction for one; raster digitisation, ±0.003, for the other). Neither source states its experimental uncertainty.
- QBlade is blade-only, while both experiments include support or end-plate effects.
- These results do **not** show that our design performs badly. They show that the fast tools cannot yet tell.

## Consequence (fixed in the preregistration)
"Not qualified": the best fast model may be used **only to rank designs**, clearly labelled as unvalidated, with validated CFD confirming the winners. Alternatively, the evaluator role moves to validated CFD. See the plan options in `plans/ASSUMPTION_REGISTER.md` and `plans/FLUENT_VALIDATION_DRAFT.md`.
