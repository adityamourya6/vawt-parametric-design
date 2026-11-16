# Measured hybrid mesh: pointwise residual localization

## Outcome

The raw density and transition-Reynolds algebraic residuals are concentrated mainly away from the airfoil at this diagnostic state. This is new evidence for the measured hybrid mesh; it is not copied from the earlier all-quad tutorial audit. The location alone does not establish a physical cause, a mesh defect, numerical repair or a trustworthy near-wall solution.

The CFL=1 fork's finite checkpoint after 401 lineage updates is preserved. A separate one-update probe exports volume/wall fields at diagnostic update-count 402 with unchanged physics, mesh and numerics. Only iteration cap/output selection changes; no new endpoint checkpoint overwrites the source. The copied restart input and source hashes are checked.

## Normalization and geometry checks

The export contains 175,775 points from 155,352 triangles and 96,874 quads. A unique nearest-node mapping matches every volume point to the native mesh within 6.85e-6 at ASCII coordinate precision. Incident corner/edge metrics support both triangle and quad winding conventions.

For density, intermittency and transition-Reynolds fields, log10(sqrt(mean(exported residual squared))) matches the same probe's logged RMS within 4.5e-9 log10 units. This verifies the field-to-history mapping before interpreting the locations.

Region shares below use **unweighted sums of raw algebraic residual squared**, matching the demonstrated history normalization. They are not cell-volume-normalized error, integrated physical error or estimates of coefficient error. Point density and residual scaling across coarse/fine cells matter. Additional named regions overlap; the near-wall proxy uses distance to wall nodes, not a solved boundary-layer thickness.

| Raw squared-residual share | Density | Intermittency | Transition Reynolds |
|---|---:|---:|---:|
| Near-airfoil box: -.2<x<1.2, abs(y)<.25 | 2.3649% | 11.2547% | 0.008619% |
| Upstream: x<-.2 | 66.6514% | 3.8241% | 50.2234% |
| Downstream: x>1.2 | 22.8629% | 52.7298% | 41.4875% |
| Largest 1% of points | 97.8009% | 98.2586% | 99.9890% |

The near-airfoil box contains 173,616 points, compared with only 615 upstream and 1,236 downstream. The remainder of each field's share is in other parts of the domain; the three displayed spatial regions do not cover every point.

The largest density residual is at approximately (-11.0244,-1.3405), with minimum incident corner quality 0.8246 and edge-length ratio 1.096. The largest transition-Reynolds residual is at (-2.0384,-6.8681), with incident quality 0.7382 and edge ratio 1.310. The largest intermittency residual is at (4.3365,3.8307), with incident quality 0.7763. These local geometric screens show no invalid corner at the maxima; they do not establish adequate spatial resolution or mesh independence.

## Unconverged turbulence observations

The TKE-based isotropic intensity diagnostic uses Tu_percent=100*sqrt(2*k/3)/norm(Momentum/Density). Exported velocity agrees with the conservative-state velocity at ASCII precision before this ratio is used.

Thirty points at x<-20, abs(y)<5 have median Tu about 0.0590% (range 0.0576-0.0601%). Eight points in -.5<x<-.2, abs(y)<.05 have median about 0.0678% (range 0.0649-0.0710%). The velocity cutoff is 0.0006 in the exported nondimensional velocity units. These sparse rectangular-window samples are unconverged, and the ratio depends on the local mean speed. They do not prove matched incident tunnel turbulence, a decay law or the cause of the residual growth.

## Verification and next decision

58 focused SU2/E387 checks pass, including analytic mixed-element/winding metrics, region-share calculations and history-normalization guards, TKE/velocity scaling, source/config/input identities and compressed volume hashes. The global/near-airfoil residual maps were inspected. Native mesh and volume exports are retained losslessly compressed; raw reproducible copies are ignored. All aerodynamic/actual-design eligibility flags remain false.

The earlier failed force/residual convergence screen still applies. A tiny near-airfoil share of the raw global RMS is not a release criterion and does not make the startup force coefficients valid. Do not relax thresholds or tune reference inputs to obtain agreement with NASA.

Next inspect spatial scaling/control-volume normalization and regional pressure/transition-state evolution, using the pinned solver definitions. This should distinguish coarse-cell algebraic-residual weighting from ongoing outer-domain/inflow adjustment before selecting another numerical or mesh change. Any farfield/mesh/inflow sensitivity must keep geometry/reference definitions explicit. The CFL study did not establish a lower-CFL cure. Section-polar, DMS and unsteady-wake qualification remain downstream; AC is deferred.
