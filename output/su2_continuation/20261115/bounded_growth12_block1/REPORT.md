# Bounded-CFL E387 continuation

This 1,001-update restart block continues the bounded schedule from
`output/su2_cfl_bounded/20261115/schedule_min1_max40_growth12`. It uses SU2
8.6.0, the same E387 mesh, one thread, and the same adaptive settings:
factor down 0.1, factor up 1.2, minimum CFL 1, maximum CFL 40, acceptable
linear residual 0.001. `AVG_CFL` remains a diagnostic screen field. The source
restart SHA-256 is recorded in `continuation.json`; the source stitched-history
hash is recorded there as well. Global history indices continue from 301 to
1301.

## Outcome

The run completed successfully and exported 1,001 finite history records.
The transition residual improved only slightly: the previous bounded block's
final-window maximum was -2.5235 log10 RMS; the new block's is -2.5493. Density
residual remained around -11.2, versus the unchanged required threshold -13.
The sampled solver screen continued at average CFL about 25.39 and two
transition linear-solver iterations. Drag's maximum successive-window mean
change was 0.252%, above the 0.1% limit; lift (0.0755%) and moment (0.0839%)
were below it. The complete numerical screen fails.

The final-window force means are diagnostic only: CL 0.607981, CD 0.0107052,
and CMz 0.0786256. These are not qualified polar coefficients. The restart
block resets solver initialization, so continuation history is retained with
an explicit global index but does not claim bitwise equivalence to an
uninterrupted run.

## Interpretation

Extending the bounded schedule by 1,001 updates did not bring the residuals
close to the existing acceptance limits. The transition residual improved by
about 0.026 log10 orders, while the drag force remains visibly drifting. Do
not extend this schedule indefinitely or promote its forces as physical data.

The next useful solver diagnostic should isolate linear-solver effort from the
CFL schedule, starting from the same archived checkpoint and keeping the
bounded CFL tuple fixed. A modest increase in `LINEAR_SOLVER_ITER` can be
compared with the current value of 5 while recording transition linear-solver
iteration/residual fields and average CFL. Keep the same convergence gates and
do not assume more inner iterations improve physical accuracy.

## Reproducibility and limits

`continuation.json`, `run.json`, `case.cfg`, `history.csv`, `stitched_history.csv`,
`solver.log`, restart files and copied mesh are retained in this folder. The
parent bounded run remains preserved. This is numerical steady-history
diagnostic evidence only; no mesh, wall-resolution, domain, experimental,
polar-qualification or VAWT performance validation is established.
