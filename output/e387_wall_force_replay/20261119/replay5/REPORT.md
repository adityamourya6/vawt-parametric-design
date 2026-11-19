# Four consecutive wall snapshots: pressure drives the trailing-edge drag alternation

Completed 2026-11-19 after remote-verified registrationaf0722907ff64ad57e098dcc08448a6be33d86ed. **The recovered four-state diagnostic passes. The three measured drag increments are pressure-dominated, with pressure-force variation concentrated near the trailing edge. This is localization of the changing force, not proof of a numerical or physical cause.**

## Coverage and replay verification

The original four-update run wrote only snapshots1-3 and still fails its original four-snapshot coverage gate. That failure remains recorded in replay4/analysis.json. This separate five-update replay was registered before execution to obtain four consecutive snapshots1-4, at completed lineages604-607. It starts from the same native602 state with unchanged CFL20/physics/mesh/numerics; only the iteration budget and wall/native output cadence differ from the protected control.

All five complete history records exactly match the cached first-five records. All three original shared native and wall snapshots are byte-identical, demonstrating reproducibility across the changed output budget. Four finite/sign snapshots, zero inner-target misses, protected inputs and exact final base/numbered identities pass. No physics or numerical parameter was tuned. This was a bounded coverage recovery; the original failed gate was not retrospectively changed.

## Force calculation and reconciliation

Use the exact mesh wall polygon and its outward median-dual boundary normal n_i. Pressure force contributions are -Cp_i*n_i/A_ref. The exported tangential-Cf contribution is Cf_i*|n_i|/A_ref. Sum their drag/lift projections and moments about the configured quarter-chord origin. Tagged SU2 v8.6.0 force/traction source identity and line ranges are pinned in experiment.json. Pressure, tangential traction and full viscous traction have distinct definitions.

Final reconstructed pressure CL/CD/CMz differs from printed coefficients by at most2.121e-7 absolute. Final history totals differ from printed totals by at most3.658e-7. Both pass the preregistered1e-6 limits, including six-decimal printed precision. This is internal force/output consistency, not experimental accuracy or independent binary-build equivalence.

The remainder is history total minus pressure minus exported tangential Cf. It includes any full normal viscous-traction contribution plus residual output-stage/precision differences. It is not an independent normal-stress measurement. Final reconciliation supports interpretation of this replay but does not establish stage equivalence for all solution/residual fields.

| Update interval | Total delta CD | Pressure | Tangential Cf | Remainder |
|---|---:|---:|---:|---:|
| 604 to605 | -.000172812 | -.000167842 | -.000003761 | -.000001209 |
| 605 to606 | +.000124833 | +.000126983 | -.000003511 | +.000001362 |
| 606 to607 | -.000117119 | -.000112444 | -.000003585 | -.000001090 |

Pressure has the same alternating sign as total drag and contributes97.12%,101.72% and96.01% of the respective signed total changes. A contribution can exceed100% because other terms offset it. Tangential Cf decreases smoothly over these intervals and does not explain the dominant alternating term. This conclusion covers only these three increments.

## Spatial localization

Post-run exploratory chordwise bins partition wall nodes: x<.1, .1<=x<.7, .7<=x<.95, x>=.95. Store both signed regional drag changes and regional sums of absolute nodal changes. The latter measures where force contributions change; it is not a physical error percentage or squared-residual share. Signed contributions can cancel.

The final5% of chord (x>=.95) contains97.8979%,95.5764% and96.9777% of absolute nodal pressure-drag-contribution changes over the three intervals. Its signed contributions are-.000164010,+.000110068 and-.000106796. This overlaps the trailing-edge region identified by the earlier density-residual map and mesh-gradation audit. The overlap does not establish a time series at the off-wall density maximum or prove the mesh transition causes the wall pressure variation.

## Checks and next mechanism

Four tests pass: output-only budgets/duplicate rejection; analytic constant/linear pressure forces with both polygon windings; preserved original coverage failure plus exact recovered-prefix/shared-snapshot checks; and independent nodal force/localization conservation. force_components.png was rendered and inspected. Every source, config, history, native/wall snapshot, force file and diagnostic array needed for the result is retained with identities. No coefficients or optimizer labels are released.

The next useful discriminator is flow-reconstruction sensitivity at this pressure hotspot, followed by a controlled local mesh-gradation study if justified. A temporary lower-order flow calculation can diagnose sensitivity but cannot become an optimized design evaluator or prove a mesh defect merely by damping the signal. Likewise, steady pseudo-iteration alternation is not a physical shedding frequency. Any next test needs a prospective bound, comparison at the same input state and explicit preservation of the second-order reference; original convergence and physical-validation gates remain unchanged.

```powershell
python -m aero.e387_wall_force_replay analyze output/e387_wall_force_replay/20261119/replay5
python -m unittest discover -s tests -p 'test_e387_wall_force*.py' -v
python -m tools.plot_e387_wall_force_replay output/e387_wall_force_replay/20261119/replay5
```
