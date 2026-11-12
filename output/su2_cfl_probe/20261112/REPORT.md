# CFL-adaptation diagnostic: sensitivity established, no repair accepted

The longer main run reached 5,004 updates but its transition residual stopped
improving late in the block. Two independent 301-iteration forks started from
that exact checkpoint, using the same mesh, binary, model and one thread each.
The only option differing between forks is CFL_ADAPT: YES versus NO.
Both retain CFL_NUMBER=1. Both forks reset numerical initialization in the
same way; neither is claimed to reproduce uninterrupted iteration bitwise.

![Common-axis fork comparison](comparison.png)

## Results under the unchanged screen

| Quantity | Adaptive CFL | Fixed CFL=1 | Requirement |
|---|---:|---:|---:|
| Cl successive mean-window change | 0.10925% | 0.00304% | <0.1% |
| Cd successive mean-window change | 0.63140% | 0.01709% | <0.1% |
| CMz successive mean-window change | 0.13377% | 0.00420% | <0.1% |
| Worst final-window density log10 RMS | -11.1545 | -11.2305 | <=-13 |
| Worst final-window LM log10 RMS | -2.3392 | -2.8843 | <=-6 |
| Complete numerical screen | Fail | Fail | All checks |

The fixed fork passes the force mean-change and span checks, but not residual
checks. The adaptive fork fails force and residual checks. The final-window
mean log10 Re-theta-equation residual is -2.35514 for adaptive and -2.93345
for fixed: a 0.5783-order difference, about 3.8x in geometric-mean reported
RMS. Both are far from the transition threshold.

## Interpretation and limits

The numerical stepping policy materially affects the reported transition
residual and apparent force stationarity. That sensitivity is established by
the matched inputs; it is not proof that fixed CFL is closer to the physically
correct solution or that adaptation alone explains every convergence issue.

Fixed CFL=1 advances the steady iteration more cautiously than the original
adaptive schedule. It can flatten force histories because it advances less,
not because the equations are solved. Its force-only pass is therefore not
accepted as convergence. No thresholds were relaxed, and no fork supplies
qualified Cl, Cd, Cm or rotor performance. CFL refers to numerical stepping
here, not a change in rotor motion, freestream or physical time.

These 301+301 diagnostic updates are separate branches, not another 602 steps
appended to the main history. The main checkpoint remains at 5,004 updates.
Both resulting fork checkpoints are retained for reproducibility, but neither
is selected as an accepted continuation or repair.

## Integrity and verification

- Exact common source checkpoint SHA-256 and identical first force values.
- Matching mesh and executable hashes; exactly one differing case option.
- Both native processes exit successfully with 301 finite history records.
- Source configs, rendered run configs, raw histories, residual assessments,
  restart inputs/outputs and the inspected common-axis plot are preserved.
- All 144 project tests pass, including the single-factor guard. Physical and
  actual-design eligibility flags remain false; accepted CAD is unchanged.

The forks ran concurrently with one solver thread each. Their wall times are
not used as a standalone performance comparison. A small fixed step has not
been shown to improve time to a fully qualified solution.

## Reproduction and next action

```
python -m aero.su2_cfl_sensitivity prepare SOURCE_RUN NEW_EXPERIMENT
python -m aero.su2_cfl_sensitivity run PATH_TO_SU2_CFD NEW_EXPERIMENT adaptive
python -m aero.su2_cfl_sensitivity run PATH_TO_SU2_CFD NEW_EXPERIMENT fixed
python -m aero.su2_cfl_sensitivity analyze NEW_EXPERIMENT
python -m aero.plot_su2_cfl_sensitivity NEW_EXPERIMENT
```

Destinations must be new. The launcher verifies the checkpoint identity before
each fork; analysis rejects mismatched binary, mesh, checkpoint or extra option
changes. The source main report is ../../su2_continuation/20261112/REPORT.md
from the output root (use the repository path for navigation).

Next record actual CFL ranges and linear-solver convergence, then test a
bounded adaptive schedule from the same saved state. This diagnostic has not
identified the best cap or proved which adaptive parameter is responsible.
Keep the present convergence limits and physical-validation gates while
testing; do not merely choose whichever force curve looks flattest.
