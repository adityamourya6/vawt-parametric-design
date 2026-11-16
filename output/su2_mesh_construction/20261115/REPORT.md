# Tutorial E387 cap, sampled chord and reference conventions

## Findings

The preserved mesh has an ordered closed airfoil boundary. Exactly two abrupt corners (>45 degree turn) bound a short straight cap. The remaining boundary turns are smaller. The cap consists of nine collinear segments between original mesh nodes 1 and 0; maximum line deviation is 1.1e-16 mesh units. This is an observed discrete construction, not recovery of the original CAD/generator.

| Quantity | Result |
|---|---:|
| Cap endpoints | (0.9941973219, 0.0003547797), (0.9942394475, 0.0007830145) |
| Cap midpoint | (0.9942183847, 0.0005688971) |
| Cap length | 0.000430301746 |
| Sampled nose node | 424, at (0.0001951341, 0.0004125501) |
| Sampled nose-to-cap-midpoint chord | 0.9940232629 |
| Chord angle to mesh X | +0.0090119 degrees |
| Cap gap / sampled chord | 0.0004328890, or 0.04329% |
| Reconstructed boundary-dual Y projection | 0.9940337689 |
| SU2 logged force reference area | 0.994034 |
| Configured Reynolds length / moment reference length | 1 / 1 |

The sampled nose is the support point opposite the cap midpoint along the self-consistent nose-to-midpoint axis. It is not a fitted continuous leading edge. Its adjacent boundary edges are about 0.00069 units long; no sub-sampling geometric accuracy is claimed. Rotation, translation, scaling and boundary-reversal checks establish the construction's numerical behavior on an analytic blunt section, not the original mesh author's intended chord convention.

NASA Table I design and measured trailing-edge gaps are 0.00166c and 0.00245c at the recorded span station. The tutorial cap is substantially thinner under the declared sampled construction. A small uniform chord rescaling alone cannot reconcile these relative gaps. The contour is therefore not established as the NASA finite-trailing-edge test geometry. Do not infer the cause of the discrepancy, or change the actual VAWT blade geometry, from this observation.

## Reference quantities are separate

Pinned SU2 v8.6.0 source (`source_excerpts.json`) establishes that REF_AREA=0 chooses the sum of selected boundary-vertex normal projections in 2D. Replaying the adjacent half-edge normal construction gives 0.9940337689, matching the log at printed precision. This is not the configured Reynolds length or moment length. The geometry-preprocessing message that calls it a reference length does not imply those inputs were replaced.

The saved case uses REYNOLDS_LENGTH=1, REF_LENGTH=1 and moment origin (0.25,0). Conditional on the sampled chord definition and the configured freestream normalization, Re_chord=200000*(0.9940232629/1)=198804.65. This conditional calculation is more specific than the earlier unsupported inference from X extent, but does not prove the original intended chord or authorize an automatic correction. Moment-origin matching/sign conventions and physical inflow matching remain separate tasks.

## Primary-source inventory and limits

The complete v8.6.0 Tutorials tree inventory has only the E387 directory, mesh and SA/SST configuration files in paths named E387. No generating geometry appears in those paths. This limited search does not prove that a generator never existed or is absent from all other sources. The repository tree SHA, queried URL and relevant paths are preserved.

The original mesh, native CAD and all solver settings are unchanged. This audit does not establish convergence, mesh independence, experimental agreement, actual-section polars or rotor performance. The previous E387 diagnostic branch remains ineligible for optimization labels.

## Verification and next step

40 focused SU2/E387 tests pass. New checks cover an analytic known-chord cap, rigid-frame and scale transformations, reversed boundary order, malformed connectivity rejection, archived mesh replay and agreement with SU2's logged projected reference. The source excerpts and construction/TE zoom figure were inspected.

Next define a separate NASA-matched benchmark geometry with an explicit choice of design or measured Table I coordinates and finite-edge treatment. Preserve interpolation and mesh-generation choices, use explicit reference dimensions, and establish numerical/mesh/domain convergence before interpreting measurement error. The tutorial must remain separate rather than silently altered. Actual-CAD section qualification still follows this benchmark work; AC is deferred.
