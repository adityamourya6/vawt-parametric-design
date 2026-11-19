# Developed-state CFL discriminator

Completed 2026-11-19. Registration77ee5213fec1368ffde3814423a2b04b84bdef14 was remotely verified before execution. **The CFL20 candidate passes numerical feasibility and improves density RMS, but fails the registered combined progress screen. Drag still alternates and intermittency residuals are higher. No setting is promoted.**

## Controlled comparison

One new ten-update CFL20 branch starts from the protected native602 state. Its control is the immutable, previously verified ten-update CFL200 NONE branch from that same state. Only CFL_NUMBER differs; spatial discretization, mesh, flow/scalar settings, physics, linear cap200, tolerance1e-6 and one-thread execution are unchanged. No control rerun or timing-speedup comparison was needed. The candidate finishes at native612 within its600-second bound.

Ten finite consecutive records, fixed CFL20, zero flow/SST/LM target misses, exact native input, finite/sign endpoint, and exact final base/numbered native/wall files pass. First minimum/maximum pseudo-step ratios match0.1 within the registered1e-8 relative tolerance. All protected source/control/audit hashes remain unchanged. Flow linear iterations47-48 compare with cached control69-71, descriptive only.

## Mean residual result

| Last-three mean log10 RMS | CFL200 control | CFL20 candidate | Candidate minus control |
|---|---:|---:|---:|
| Density | -7.894445977 | -8.237153751 | -.342707775 |
| Intermittency | -6.306517077 | -6.043040353 | +.263476724 |
| Transition-Re | -1.849944763 | -1.780535632 | +.069409131 |

Density passes the prospective0.05-log improvement screen. Intermittency exceeds the allowed+.10 safeguard, so the combined safeguard fails. Lower global CFL also lowers scalar pseudo-steps: endpoint wall outputs show flow/scalar CFL200/200 for the cached control and20/20 for the candidate. Therefore this was not a flow-only damping experiment.

## Alternation result and method limitation

The registered ten-record linear-trend-plus-alternating projection returns candidate/control amplitude ratios14.61895 for density logRMS and1.16613 for CD; both fail the required<=.5. Keep this result unchanged.

**The density projection must not be interpreted as a fourteen-fold physical or numerical oscillation increase.** Raw candidate density logRMS decreases strictly at every update, with zero increment sign reversals versus eight of eight possible in the control. Curved startup drift remains after linear detrending and leaks into the fitted alternating coefficient. A monotone exponential fixture reproduces this limitation. These post-run shape checks clarify interpretation and do not replace the registered screen. Drag retains eight of eight increment sign reversals in both branches; its fitted alternating peak-to-peak is .000135243 candidate versus .000115976 control. The drag and intermittency failures independently prevent promotion even without interpreting the contaminated density projection.

This gives a useful separation: lowering global CFL changes the density trajectory strongly while the drag zigzag persists. It does not establish that density and drag alternation have the same mechanism, identify physical unsteadiness, demonstrate mesh causation or resolve the longer slow drift. Neither ten-update branch qualifies the original300-record stationarity screen or experimental agreement.

## Verification and decision

Five tests pass: declared-only CFL change/duplicate rejection, analytic damping/safeguard fixture, a monotone-curvature counterexample, independent input/endpoint checks, and independent residual-screen/no-release checks. paired_histories.png was rendered and inspected. The curved density transient and persistent drag zigzag are visible. Compressed mesh, native inputs/endpoints, wall outputs, configs, histories, logs and receipts are retained; raw meshes are excluded from Git.

No production change or physical/optimizer label is released. Do not extend either short branch automatically. Before another tuning experiment, replay four unchanged CFL20 updates with wall output every update, requiring exact replay of the cached first four history records. Use the established pressure-force reintegration and tagged traction definitions to determine whether alternating drag comes mainly from pressure, tangential skin friction or the remaining viscous contribution. Verify normalization and final printed-force agreement before attributing a component. This diagnostic changes output cadence only and cannot itself qualify performance.

```powershell
python -m aero.e387_developed_cfl_probe analyze output/e387_developed_cfl/20261119/matched10
python -m unittest discover -s tests -p 'test_e387_developed_cfl*.py' -v
python -m tools.plot_e387_developed_cfl_probe output/e387_developed_cfl/20261119/matched10
```
