# QBlade compatibility: three TSRs

The same inferred arc-width/Buhl, mean-wake loading normalization, conditional
nonpositive-velocity floor and induction limits were used for every replay.
No TSR-specific fitting or parameter adjustment was applied. These are the
independent straight NACA0021 fixture calculations, not the accepted CAD blades.

| TSR | Native Cp | Replay Cp | Relative difference | Native cells at 500 iterations | Max speed difference outside those cells |
|---|---:|---:|---:|---:|---:|
| 2 | 0.38910589 | 0.38909139 | -0.00373% | 0 | 0.00039231 m/s |
| 2.5 | 0.52093297 | 0.51940538 | -0.29324% | 6 | 0.00024585 m/s |
| 3 | 0.44431511 | 0.44335653 | -0.21574% | 6 | 0.00034158 m/s |

## What differs

At TSR 2.5 the native iteration-limit cells are 197.5 through 222.5 degrees.
At TSR 3 they are 187.5 through 212.5 degrees. Both groups are downstream.
Maximum disk-speed discrepancies including those cells are respectively
0.181636 and 0.241226 m/s. Outside the native iteration-limit groups the
histories agree closely. The native Cp values therefore remain unqualified
reference outputs rather than converged targets to force the replay to match.

The replay solves residual roots directly and labels constrained endpoints;
it does not emulate QBlade's finite relaxed iteration sequence. It has 9, 9
and 10 constrained cells at TSR 2, 2.5 and 3. Each numerical completion is
a reference experiment, not physical validation or strict residual-only
acceptance. Root scanning is finite and cannot prove global uniqueness.

## Curve identity and reproducibility

The native archive contains three velocity/iteration curves with identical
wind labels. TSR 2 was independently isolated and identified previously.
The remaining assignment was checked over all six permutations by disk-speed
RMS error: [0,1,2] has total RMS 0.06325 m/s; the next assignment is 0.76799.
Thus TSR 2.5 and 3 curve identities have strong numerical support but have not
been separately isolated through the GUI. This distinction remains in the JSON.

`python -m aero.qblade_compatibility_campaign` produces the archive in a new
directory and refuses to overwrite an existing directory. To repeat without
overwriting this checkpoint:

```
from pathlib import Path
from aero.qblade_compatibility_campaign import campaign
campaign(Path('output/qblade_compatibility/repeat'))
```

The comparison JSON records LF-normalized source/input hashes and all RMS
assignments. Each TSR JSON retains native iterations and speed errors per cell,
including iteration-limit flags. Existing reference files, strict solver
defaults and CAD were preserved.

## Next qualification

The conventions carry across all three TSRs in the cells without native
iteration-limit flags. Next establish azimuthal-grid refinement of the replay,
then rerun the native cases with a convergence diagnostic if a tighter Cp
comparison is needed. Raising an iteration limit alone is not evidence of
convergence. Dynamic stall, tip effects, actual CAD profile polars and physical
validation remain outside this fixture comparison. No aerodynamic or
actual-design acceptance gate is promoted by this campaign.
