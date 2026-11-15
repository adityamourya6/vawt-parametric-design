# Matched gradient-discretization experiment

## Question and control

Does replacing Green-Gauss gradients with inverse-distance weighted least squares resolve the E387 nonlinear stall? The official SU2 E387 V&V page lists weighted least squares, which motivates this numerical sensitivity experiment but does not make this case equivalent to that validation setup.

The existing 301-update Green-Gauss block is the matched control. The new run uses exactly the same restart, mesh, pinned SU2 8.6.0 executable, physical settings, 301 updates, fixed CFL 25.393, cap 20 and one thread. NUM_METHOD_GRAD is the sole saved case-option difference. SU2 confirms weighted least squares for both upwind reconstruction and viscous/source terms; this experiment does not isolate those two uses from each other.

## Result

| Existing history screen | Green-Gauss | Weighted least squares | Limit |
|---|---:|---:|---:|
| Maximum successive drag-window mean drift | 0.39573% | 0.37947% | <0.1% |
| Worst final-window density log RMS | -11.20712 | -11.00507 | <=-13 |
| Worst final-window transition log RMS | -3.58525 | -3.45376 | <=-6 |
| Flow/turbulence/transition inner tolerance misses | 0 / 0 / 0 | 0 / 0 / 0 | Inner targets attained |
| Overall steady screen | Fail | Fail | Pass required |

Lift and moment satisfy their force span/drift screens in both blocks; drag does not. The WLS run completes normally in approximately 520 seconds and uses at most 12 flow linear iterations. Its changed discrete operator initially increases residuals before adjustment; that jump is not an accuracy verdict. The transition Reynolds residual decreases and then rebounds late, similar to the unresolved qualitative behavior of the control. No converged coefficient comparison or physical accuracy ranking is possible from these endpoints.

## Decision

WLS alone is not accepted as the convergence remedy over this tested window. The initial adjustment and incomplete convergence prevent a claim that WLS is generally inferior, and no mesh-independent solution has been established for either operator. Further blind increases in the linear cap or repeated extension of this same block are not justified by this experiment.

Next locate the pointwise residual concentration and inspect the associated mesh topology/quality, using a separate one-update output probe from a saved checkpoint. Preserve the main runs and distinguish the exported algebraic residual field from any differently normalized history RMS. Residual location may support a more specific next hypothesis; it does not by itself prove a mesh defect or physical unsteadiness.

## Verification and scope

Twenty-nine focused SU2 tests pass, including exact case-difference checks, source/mesh fingerprints, full-history assessment replay and null qualified metrics. The four-panel comparison chart was inspected. Raw histories, checkpoints, settings and solver output are retained. No actual-section polar, CFD benchmark validation or CAD performance ranking is released.

Reference: [SU2 LM/E387 V&V numerical schemes](https://su2code.github.io/vandv/LM_transition/).
