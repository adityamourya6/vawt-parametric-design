# Saved-state evolution: measured E387 updates 301 to 401

## Result

**The near-airfoil solution is still evolving substantially.** Over the recorded 100-update fixed-CFL=1 continuation, area-weighted relative L2 changes near the airfoil are about 6.92% in velocity, 5.67% in intermittency and 8.29% in transition Reynolds number. The same wall points show a 61.24% relative L2 change in pressure coefficient. This contradicts an assumption that only an inconsequential farfield residual remains.

These are changes between two unqualified states, not error against experiment, physical-time evolution or a new convergence test. The previous failed force/raw-residual screen remains in force. No polar or actual-design performance is released.

## Lineage and method

The initial state is the saved 301-update fresh block; the final state is the CFL=1 matched-study fork after another 100 updates. Its copied restart-input hash matches the initial checkpoint. Both checkpoints match their previously recorded assessment hashes, have the same 175,775 coordinates in the same order and contain finite pinned-format SST-LM fields. Configuration hashes and paired option differences are checked; differences are restricted to iteration/restart controls. No mesh, physical input, solver setting or source checkpoint is changed by this read-only analysis.

Median-dual nodal areas from the preceding audited reconstruction are mapped to checkpoint coordinates through a unique native-mesh mapping. For an initial field a_i, final field b_i and positive weights w_i, the relative L2 change is sqrt(sum(w_i*norm(b_i-a_i)^2)/sum(w_i*norm(a_i)^2)). Absolute RMS change and initial/final means are also retained. If the baseline norm is zero, relative change is undefined rather than replaced by a fabricated value.

Point weighting uses w_i=1. Area weighting uses the same source-verified median-dual areas. Region assignment is by node position, not geometric clipping of dual cells. Regional percentages use their own baseline norms and must not be compared as absolute errors. Velocity is recovered directly from momentum/density; total energy is retained as its native field. No unverified pressure/EOS reconstruction is used for volume data. Wall pressure coefficient is compared directly from the saved SU2 wall exports.

## Regional area-weighted changes

| Field | Near airfoil | Upstream | Downstream | Other |
|---|---:|---:|---:|---:|
| Density | 0.5966% | 0.01244% | 0.01046% | 0.03411% |
| Velocity | 6.9226% | 0.2266% | 0.1585% | 0.5708% |
| Total energy density | 0.8350% | 0.01739% | 0.01476% | 0.04760% |
| Intermittency | 5.6701% | 0.07666% | 0.2112% | 0.9648% |
| Transition Reynolds | 8.2925% | 2.2491% | 2.2566% | 5.0642% |

Near airfoil is -.2<x<1.2 and abs(y)<.25; upstream x<-.2; downstream x>1.2; other is the remainder. Full point-weighted results, TKE/omega changes, absolute RMS changes and maximum-change locations are retained in `analysis.json`. Tiny baseline fields and imposed wall values can affect relative metrics; no universal physical tolerance is inferred.

## Wall evolution

| Same-point wall quantity | Relative L2 change |
|---|---:|
| Pressure coefficient | 61.2383% |
| Skin-friction vector | 14.8347% |
| Intermittency/effective intermittency | 18.6764% |
| y+ | 7.8847% |

Wall geometry/order is identical. These are point-weighted changes, not wall-arc-weighted integrals or measurement errors. A y+ value below one and a small raw near-wall residual share do not establish a settled pressure or transition solution.

## Verification and next decision

63 focused SU2/E387 tests pass. New tests check analytic scalar/vector weighted changes, zero-baseline handling, invalid input rejection, exact coordinate identity, source hashes and lineage, regional counts/area conservation and retained false eligibility. A fresh guarded analysis in a temporary directory reproduces the archived report exactly. The regional/wall figure was inspected. No new CFD run was required.

Together with the residual-scaling audit, this rules out accepting the current near-wall solution based on remote raw RMS hotspots. The lower-CFL comparison did not establish a cure and largely follows the same force progression at equal nominal CFL budget. The evidence is consistent with unfinished coupled settling, but it does not prove that startup is the sole cause or exclude discretization/model/initialization problems.

A reasonable next bounded experiment is a conservative pseudo-time acceleration candidate (for example fixed CFL2 against the existing CFL1 control from the same 301-update state), with a registered cap, matched-budget diagnostics, inner/state/wall monitoring and unchanged acceptance criteria. It should test progress, not calibrate to NASA coefficients or be promoted merely because it changes faster. If state/residual behavior becomes worse or nonfinite, retain the control and investigate initialization/discretization. Physical benchmark, mesh/domain/inflow sensitivity and actual-section polar qualification remain required; AC is deferred.
