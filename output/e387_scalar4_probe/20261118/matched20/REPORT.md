# Shared scalar factor1/4 matched-start probe

Date: 2026-11-18. Two registered20-update branches from the identical protected CFL2 lineage1710 endpoint. Only CFL_REDUCTION_TURB differs between paired configurations (1 versus4). Flow CFL2, fixed adaptation policy, physics, cap80, tolerance1e-6, one thread and automatic guard remain unchanged. This is a shared SST/LM pseudo-time sensitivity, not an isolated LM or blade-design parameter change.

## Completed checks

Both branches complete20 finite consecutive records with zero flow/SST/LM inner-target misses. Native and wall endpoints are finite and pass the limited sign checks. Numbered index19 maps to20 completed updates and lineage1730; base and numbered native/wall endpoints match by hash. Source files remain unchanged. The control's first record exactly reproduces the previous one-update volume-export probe despite the output-policy difference. Source, audit, binary, mesh and control-probe identities are pinned in experiment.json.

## Results

| Final-ten mean log10 RMS | Factor1 | Factor4 | Factor4 minus1 |
|---|---:|---:|---:|
| Density | -9.067482045 | -9.067481611 | +4.335e-7 |
| Intermittency | -5.309473061 | -5.343645163 | -0.034172101 |
| Transition Reynolds number | -2.029282773 | -2.261632564 | -0.232349790 |

Maximum paired force-trace differences are CL2.30e-8, CD1.90e-9, CMz9.11e-9. Source-to-end wall skin-friction changes are0.771573% in both branches; paired wall Cf difference is only5.596e-7% in the stored relative L2 metric. Paired wall intermittency differs by1.9933%. Ending spatial residual fields were not re-exported in this20-update trial, so the observed global residual improvement cannot be assigned to a specific ending region from this test alone.

## Interpretation and decision

Factor4 demonstrates a stronger scalar-relaxation effect over this interval with negligible force-trace differences. The density and drag curves nearly overlap. This is useful evidence that lowering the scalar residual alone does not demonstrate that force drift is resolved. The short horizon cannot rule out later coupled effects or establish a root cause.

Neither branch can qualify the unchanged three100-window history screen. The preceding long-run force/density/transition failures remain unresolved. No factor, aerodynamic coefficient, polar, optimizer label or geometry change is promoted. These are numerical solver settings, not turbine performance gains.

Next target the remaining flow/wall-shear trajectory: audit available local flow time-step and update-limiting diagnostics and the retained boundary-layer initialization before selecting a controlled flow-convergence hypothesis. Keep the spatial residual and normalization evidence from the endpoint audit; keep physical settings and acceptance criteria explicit. A scalar residual decrease alone does not justify another long extension or a release.

## Verification and reproduction

Four configuration/provenance/archive tests pass. They cover allowed parameter/budget changes and ambiguous-input rejection, common native starts, protected source hashes, exact control replay, endpoint mapping/signs, fixed flow CFL and explicit short-probe non-promotion. The comparison figure was visually inspected. Earlier endpoint residual audit tests separately verify the raw RMS normalization; this trial does not claim physical or CFD-model validation.

Use python -m aero.e387_scalar4_probe prepare <new-root>, then python -m aero.e387_scalar4_probe run <root>, and python -m tools.plot_e387_scalar4 <root>. The compressed mesh regenerates ignored decompressed copies. comparison.json, run metadata, native/wall checkpoints and complete histories are retained.
