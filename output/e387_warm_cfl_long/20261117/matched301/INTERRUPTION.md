# Interrupted comparison observed on 2026-11-18

No SU2 or Python process was observed when work resumed. CFL 2 retains 80 complete records and CFL 5 retains 64, with no inner-target misses and exact 20-update pilot prefixes. No run.json completion metadata or numbered endpoint exists. The cause is unknown. Preserve this incomplete evidence; do not call it a converged result, a solver failure, or a physical instability.

INTERRUPTION.json pins all retained branch artifacts except ignored decompressed mesh copies, and confirms protected source hashes. New compressed mesh copies are exact copies of the existing protected mesh archive. Recovery must rerun both branches from the original common state 1409 because no later restart was saved. Retain settings, budgets and guards, and compare all 80/64 available history records against the recovery prefixes.
