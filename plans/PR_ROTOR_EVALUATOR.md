# PR: Rotor-level evaluator qualification, helical representation and optimisation framework

**Branch:** `experiment/rotor-evaluator-validation`, 41 commits.
**Suggested base:** `experiment/e387-fixed-exterior` (its parent, commit `92d6996`), so the diff shows only this work. Against `main` it would also carry the ~178 E387 commits.
**Status:** for review, not for merging yet. Two preregistered CFD studies are still running.

## Why
Ranking helical designs needs an aerodynamic evaluator that is credible **at the rotor level** for this geometry. Section-polar CFD convergence (E387) cannot establish that, so this branch tests evaluators against measured rotor data and CFD.

Every test was **preregistered**: criteria were committed and pushed before results. Gates were never retuned; amendments are labelled.

## Results so far
| Study | Verdict | Report |
| --- | --- | --- |
| Existing straight DMS vs measured UNH-RVAT Cp-TSR (CC BY 4.0 data archived with hashes) | **Fail.** Solves at no more than 7 of 25 points per speed; peak 3–4× low | `output/rotor_validation/20261120/REPORT.md` |
| QBlade LLFVW + OYE vs UNH-RVAT, 1.0 m/s | **Preregistered fail** on periodicity (−0.0115 > 0.010); a labelled post-hoc 24-revolution rerun passes. Peak at the right TSR, Cp 0.30 vs 0.26 | `…/qblade_llfvw/REPORT.md` |
| Same, 0.6 m/s | **Pass**, no amendment | `…/qblade_llfvw_u0p6/REPORT.md` |
| QBlade on helical design (stand-in polar, 12.8° twist) | **Fail** feasibility | `output/helical_qblade/20261120/REPORT.md` |
| QBlade helical geometry placement | **Pass**: ≤ 0.33 mm, ≤ 0.42°; twist sign verified directly | `…/geometry_check/REPORT.md` |
| Unwrapped-section polar (XFOIL) gate P1 | **Fail**: coverage gaps at Re 1e5 and 3.6e5 | `output/profile_polars/20261120/` |
| XFOIL vs measured NACA 0021 | Attached range good; **stall missed**, post-stall drag 2–4× low | `…/xfoil_reliability/REPORT.md` |
| Corrected 3D helical QBlade retest (unwrapped placement, hybrid polars) | **Fail** on F4 (circulation cap), though numerically stable. Cp negative at every TSR | `output/helical_qblade/20261121/REPORT.md` |
| Wind sweep 4–10 m/s and TSR 0.5–2.0 (information) | Hybrid negative everywhere; XFOIL-only at most Cp ≈ +0.05 | `…/20261121/wind_sweep/REPORT.md` |
| Lower-solidity what-if, σ 0.35–0.75 (information) | Still at most +0.05: **low-Re section drag, not solidity, is the main limit** in this model | `…/20261121/solidity_whatif/REPORT.md` |
| Ordering test fast routes (30 QBlade runs; SU2 reference pending) | Rankings **flip with the polar choice**; c08 not evaluable on any route (O0) | `output/ordering_test/20261121/` |

**Key physical finding:** the recovered helical sections are **conformally wrapped** on the rotation circle. The ~9% camber and ~13° chord angle are one feature; unwrapped, the sections are near-symmetric 11–15% foils with about −1° residual twist. The earlier helical failure used a representation that kept the angle but dropped the compensating camber.

**Scope note:** the QBlade straight-rotor evidence is one rotor at two speeds. It covers operating conditions, not different geometries.

## Running (results pending)
- **SU2 2D URANS vs QBlade** at c/R 0.8 with a c/R 0.28 control, plus amendments: A (the actual wrapped CAD section) and B (inner-iteration gate; decision logic fixed so failed numerics give "inconclusive").
  6 of 11 cases complete. A dry run on partial data shows the periodicity gate N1 will fail (control TSR 2.0: −0.019; dφ 1°: 0.0106), so the verdict is expected to be "inconclusive (numerics)". Gates are not being retuned.
- **Ordering test SU2 reference** (amendment R: 16 revolutions; R3 on the c/R 0.8 numerics). It runs after the main study. The fast-route QBlade runs are complete.

## Open decisions (user)
- **Polar route:** measured NACA 0018 polars at Re 3e4–1.6e5 (Rogowski et al. 2025, CC BY 4.0) are identified but not yet downloaded (`plans/LOW_RE_POLAR_SOURCES.md`).
- **Design space:** thinner low-Re sections or a larger rotor are held until SU2 reports.

## Also added
- `aero/operating_conditions.json`: approved 6 m/s design wind, 4–10 m/s range, current size.
- `aero/optimisation.py`: constrained Bayesian optimisation (approved bounds, Python geometry export with envelope screen, pluggable evaluator, GP + feasibility classifier, resumable log). Demonstrated with a **non-physical** stand-in only.
- Tooling: QBlade SIL case writer (custom and per-station polars, 2-point toggle), QBlade kinematic geometry probe, SU2 2D rotating-rotor builder (low-Mach compressible SA, rigid rotation), conformal unwrapping, hybrid polars.

## Review history
An independent review (ChatGPT) found five issues. All were fixed in `5f53c3f` and `plans/HANDOFF.md`:
- the verdict could pass despite failed numerics;
- the straight-rotor summary was overstated;
- an inner-iteration check was missing;
- a failed run could look finished;
- the restart file was deleted on failure.

The pushed tag `qblade-straight-rotor-validation-v1` overstates the 1.0 m/s result. `plans/HANDOFF.md` and `CHANGELOG.md` carry the correction; the tag was not rewritten.

## Tests
- 349 tests; all tests added on this branch pass.
- **3 pre-existing E387 tests fail on any fresh checkout,** independent of this branch:
  - `test_e387_hotspot_transport_audit` and `test_e387_trailing_edge_audit` need solver files present only as untracked files in the main working folder;
  - `test_e387_lowmach_comparison` hashes `output/e387_lowmach_audit/20261116/audit.json`, whose recorded hash matches a CRLF copy, while `.gitattributes` makes fresh checkouts LF.
- They pass in the original main working folder (314/314 before this branch).

## Not changed
CAD, accepted geometry, approved bounds, the rotation policy and all E387 work.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
