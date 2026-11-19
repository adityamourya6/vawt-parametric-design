# Four-update wall replay: incomplete registered snapshot coverage

The four history records exactly reproduce the protected CFL20 control prefix. All three available native/wall snapshots pass finite/sign and file-identity checks; source hashes are preserved. Final pressure reintegration agrees with printed CL/CD/CMz within4.96e-7 absolute, below the declared1e-6 tolerance. Final history totals also reconcile with the printed force file.

However, only snapshot indices1,2,3 were written. The registered expectation included0,1,2,3, so registered_snapshot_coverage_passed and numerical_integrity_passed remain **false**. The solver completed successfully; archive coverage, not the nonlinear solve, missed this requirement. No missing first snapshot is fabricated and no original threshold is relaxed.

The available-state force decomposition is exploratory: drag increments604-to605 and605-to606 are-.000172812 and+.000124833. Pressure contributions are-.000167842 and+.000126983; tangential-Cf contributions are much smaller and negative. This points toward pressure variation but does not close the registered four-state diagnostic or establish cause.

A separate, prospective five-update replay is registered before execution. It requires exact first-five cached history replay, four consecutive snapshots1-4, and byte-identical reproduction of these original native/wall snapshots1-3. Only budget/output cadence change. The original failed coverage record remains preserved. This is a bounded output-coverage recovery, not relaxation of convergence or physical qualification.
