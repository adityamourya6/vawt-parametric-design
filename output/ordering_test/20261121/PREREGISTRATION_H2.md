# Amendment H2 (preregistered): thickness-matched hybrid route `hybrid15`

Written before any ordering-test SU2 result and before any `hybrid15` polar or QBlade run. Existing routes, gates and designations are unchanged.

## Why
`output/profile_polars/20261120/low_re_stall_evidence/REPORT.md` shows:
- all measured-based sources agree on early stall (7–10°) at Re ≤ 1e5;
- the `hybrid` route borrows its stall from a **21%**-thick foil, while the designs' unwrapped sections are **11–15%** thick;
- thinner Sheldahl foils have higher maximum lift at low Reynolds number.

## Route `hybrid15`
Identical to `hybrid` (PREREGISTRATION_H.md), except that the stall angle and the stall/post-stall data come from **Sheldahl NACA 0015** (Sandia CACTUS file, BSD-3-Clause, archived and hash-verified in `references/aero/sheldahl_cactus/`, linear-in-α and log-Re interpolation). Everything else is unchanged: the XFOIL attached range (identical runs, reused), the blend to 30°, the table rule, the evaluability rule and the QBlade settings.

## Gates and designation
- `hybrid15` is evaluated with the same R1–R3, O0, O1 and O2 gates, separately and with no best-of-three selection.
- **Designation:** `hybrid` stays the preregistered primary route. If `hybrid` and `hybrid15` disagree, that disagreement is itself reported as a measure of how sensitive the ranking is to the stall data. If only `hybrid15` passes, it is reported but not adopted without a further review.
