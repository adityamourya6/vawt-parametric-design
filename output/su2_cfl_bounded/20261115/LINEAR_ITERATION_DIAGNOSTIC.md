# Transition linear-solver iteration-cap diagnostic

## Matched setup

Two 301-update forks start from the same saved E387 checkpoint at global
update 5,004, with the same mesh, SU2 8.6.0 executable, one thread, restart,
bounded adaptive CFL schedule, and convergence policy. The diagnostic fork
raises `LINEAR_SOLVER_ITER` from 5 to 10. `AVG_CFL` is reported to the console
as an observational field. The paired cap-5 run is
`schedule_min1_max40_growth12/`; the cap-10 run is `linear_iter10/`.

## Result

The transition linear solver reports **2 iterations at every displayed
sample** in both forks. Thus a cap of 5 was not binding in this short run, and
raising it to 10 did not increase reported transition linear-solver iterations
at those samples. By update 50, average CFL was about 25.393 with cap 5 and
39.993 with cap 10. The logs do not establish that the cap was inactive for
every other coupled equation system or at every unsampled iteration.

The cap-10 fork ends with maximum final-window transition log10 RMS -2.3348
and density log10 RMS -11.1530. Its maximum successive force-window changes
are 0.1090% for lift, 0.6278% for drag, and 0.1345% for moment; all exceed the
0.1% limit by a small amount for lift and moment, and substantially for drag.
The unchanged screen therefore fails. The cap-5 bounded schedule also failed;
its CFL settled near 25.39, with transition residual -2.5235 and drag drift
0.3982%.

## Conclusion

The configured inner-iteration cap is not the active limiter in this case at
the tested settings. The cap-10 fork's higher average CFL and poorer force
stationarity do not justify accepting it; both forks remain numerical
diagnostics with no qualified polar or physical validation. Further blind
increases to this cap are not warranted. The next solver investigation should
use the observed adaptation and linear residual history to identify an active
numerical bottleneck before selecting another control to vary.

Full evidence is in the two run folders, including configurations, restart
hashes, meshes, histories, console logs, run reports and convergence screens.
