# Serial regression mismatch resolved

Only thread count was varied; both runs use the same supplied NACA0012
config and mesh with ITER=21, history enabled and no restart. This produces
the exact inner iteration 20 used in the official v8.6.0 serial regression.
The official harness uses test_iter+1, so the previous CSV index convention
was correct. No iteration shifting or tolerance relaxation is needed.

One thread reproduces all four published values within 4.34e-7 absolute
error, passing a 1e-5 numerical screen. Two threads reproduce the preceding
differences (up to 0.15007), isolating thread count as the control responsible
for the observed discrepancy in this case. This does not diagnose the internal
parallel algorithm or imply that final converged forces differ by that amount.

The batch adapter now defaults to one thread; callers can explicitly request
more threads, which requires separate regression/performance qualification.
Both histories, configurations and solver identities are retained. Numerical
serial regression success is not low-Re transition or physical validation.

`python -m aero.su2_regression` recreates the comparison from archived histories.
To rerun, call aero.su2_backend.run with the prior reference config and mesh,
iterations=21 and threads=1/2 into new destinations. Raw solver bytes are
preserved by Git attributes. No CAD or physical settings changed.
