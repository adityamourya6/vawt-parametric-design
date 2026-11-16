# Automatic history guard verified

The runner now accepts a read-only stop callback, polls it while its own child runs, terminates that child on a reported failure, and records an explicit failed result. A stop reason or malformed/nonfinite history prevents promotion even if a success banner exists. The existing unguarded execution path is retained.

Thirty-seven focused backend/SU2 tests pass, including owned-child termination and rejection of a success banner after a guard stop, plus retention of failed metadata for nonfinite history. The E387 callback uses the existing five-consecutive-inner-miss rule; malformed/nonfinite complete records also stop via the runner's guard-error path.

A guarded three-update serial replay from the1008-update state matches the previously verified numbered-output trajectory exactly: complete numeric histories, native endpoint and wall file hashes. The guard is invoked11 times; no stop is requested. Source files and physical settings remain unchanged. experiment.json and analysis.json retain input identities and guard observations; all raw inputs/outputs are preserved.

This verifies short process-control behavior, not future aerodynamic accuracy or every possible operating-system failure. No physical/polar flag is promoted. Next use this guard with the continuous301-update numbered-checkpoint trial; its existing iteration/time bounds and original convergence policy remain unchanged.
