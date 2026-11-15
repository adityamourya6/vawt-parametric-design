# Fixed-CFL numerical repeatability and restart investigation

## Predeclared experiment

The saved 5,004-update E387 SST-LM checkpoint, mesh and SU2 8.6.0 executable were pinned by SHA-256. Four serial runs used fixed CFL 1: continuous 40 updates, an independent repeat of 40 updates, a 20-update first leg, and 20 further updates from that first leg's restart. Count and alignment conventions and strict numerical tolerances were saved in experiment.json before running. Physical inputs, mesh and turbulence/transition choices were held fixed. Output frequency and screen frequency were changed to capture checkpoints and every sample.

## Result

All four runs completed the requested counts. The duplicate 40-update force/residual histories and final pointwise solution fields are identical at stored precision. The split second leg reproduces continuous rows 20 through 39 exactly at saved history precision for CL, CD, CMz and all eight equation RMS residuals. Final LM_gamma and LM_Re_t fields are identical. Other solution-field differences are at roundoff scale: maximum relative L2 error is approximately 6.15e-18. Both comparisons pass the predeclared force-absolute 1e-10, log-residual-absolute 1e-6 and field-relative-L2 1e-9 screens.

Source checkpoint bytes are preserved. Coordinates, density, momentum, energy, SST k/omega and both LM state variables are present in the binary restarts. Field identity is checked directly; it is not inferred from the order of screen requests. source_definitions.json records hashes and relevant declarations from the official SU2 v8.6.0 CFlowOutput.cpp and binary writer source.

## Implication and limits

For this checkpoint, fixed CFL and short serial window, restart field loss and nondeterministic repeat execution are not supported as explanations of the stall. This does not establish adaptive-CFL restart equivalence, all compiler/platform reproducibility, long-window convergence or aerodynamic accuracy. The next diagnostic can use matched restarts, fixed CFL and recorded linear-solver effort for all coupled systems to isolate why changing a global solver cap affected earlier adaptive runs.

## Reproduction

Run `python -m aero.su2_reproducibility NEW_DIRECTORY` from the repository root. Existing output is never overwritten. comparison.json retains per-field errors, source_definitions.json records version-pinned source references, and each run retains raw histories, logs, configs, mesh and input/output checkpoint files. The focused tests replay the saved comparisons, verify all input fingerprints and reject an incompatible binary precision header.
