# Flow pseudo-time source audit and registered probe

Two tagged SU2 v8.6.0 files were fetched and verified against recorded SHA-256 values. Exact excerpts and the protected source-state hashes are in audit.json. Source options match the saved factor-1 lineage-1409 endpoint.

For viscous nodes with nonzero volume, the initial local step is limited by convective and viscous spectral contributions and MAX_DELTA_TIME: min(CFL V / lambda_inv, CFL 0.25 V^2 / lambda_visc, dt_max). This is a source-path description, not a reconstruction of runtime local steps or all periodic/marching adjustments. At the same unclipped state a 2-to-5 change scales the candidate step by 2.5; subsequent evolving states need not share that ratio. The implicit diagonal uses V/dt, or its low-Mach preconditioner block. Increasing CFL can reduce pseudo-time diagonal dominance and increase linear-solver effort. The spectral estimates include acoustic and viscous terms; wall spacing alone cannot establish which limits a node.

The declared probe has two 20-update branches, fixed flow CFL 2 and 5, identical starts at 1409, scalar ratio 1, one thread, cap 80 and tolerance 1e-6. Existing five-consecutive-inner-miss and nonfinite-history guards remain active. Any inner-target miss prevents numerical candidate promotion. Both completed endpoints require finite/sign checks and protected-source hashes. Compare force/residual histories, wall changes and measured runtime; retain failures. Runtime budget is 1200 seconds per branch, an operational polling bound.

A fixed scalar ratio means flow-CFL changes also affect SST/LM pseudo-time steps. This is coupled numerical sensitivity, not a momentum-only or physical-time experiment. Twenty updates cannot satisfy the unchanged three-window convergence screen. No physical cause, qualified coefficient or optimized-design label is released.

Verification: complete downloaded file hashes match pinned values, expected source options match, and all seven protected saved-state file hashes exactly match the preceding audit. No CFD has been run for this source-audit checkpoint.
