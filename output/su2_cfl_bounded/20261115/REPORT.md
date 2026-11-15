# Bounded adaptive CFL restart diagnostic

## Purpose and setup

This short diagnostic continues the archived E387 SST transition case from the
same 5,004-update steady restart used by the adaptive/fixed comparison. It uses
SU2 8.6.0, the same mesh, one thread, and 301 updates. The only solver-control
change is the adaptive schedule tuple: factor down 0.1, factor up 1.2, minimum
CFL 1, maximum CFL 40, acceptable linear residual 0.001, start iteration 0.
`AVG_CFL` was added to screen output for observation. The saved restart hash is
`a9e76086193be6123b2ad02337ff6659f972e3a992ab9cb0d5d03d7020f31435`.

## Observed behavior

The average CFL began at 1.2, rose to 7.4295 by update 10, dipped to 3.8333 at
20, rose to 25.393 by update 50, and stayed near 25.393 through update 300.
It did not reach the configured ceiling of 40. The transition linear solve
used two iterations at each displayed screen sample; its reported log residual
was approximately -10.04 initially and -10.02 at the end. These observations
describe this restart and this short schedule only.

The unchanged history screen still fails. Lift and moment force-window drift
pass their 0.1% limits; drag drift is about 0.398%, above its limit. Maximum
final-window density log10 RMS is -11.207 (limit -13); maximum transition log10
RMS is -2.523 (limit -6). No qualified polar point or aerodynamic validation
results.

## Interpretation

This schedule avoids the previous diagnostic's mistake: its minimum CFL was
40, so the advertised growth-factor change could not be observed. With the
bounded schedule, CFL adapts but settles near 25.4 during this short block. The
result does not converge the transition model. It also does not establish that
25.4 is optimal, that the same behavior persists during a longer continuation,
or that the resulting force coefficients are physically correct.

For comparison, the original adaptive fork reached average CFL 40 immediately
and ended with maximum transition log10 RMS -2.339; fixed CFL 1 made forces
look steadier but ended at -2.884. All fail the -6 transition residual limit.
These are restart forks and should not be interpreted as equal pseudo-time
advances or physical polar predictions.

## Artifacts and scope

The reproducible runner is `aero/su2_bounded_cfl.py`. Run outputs, source
fingerprints, input config, restart copy, mesh copy, force history, solver log
and gate result are in `schedule_min1_max40_growth12/`. The earlier pinned-minimum
trial is preserved in `growth12/` and is not counted as an effective bounded
growth test.

The next numerical question is whether the transition residual stalls at this
bounded schedule over a longer controlled block, and whether the linear solver
reports stronger convergence under a separately designed setting. Do not
relax acceptance thresholds or promote these results as a VAWT polar.
