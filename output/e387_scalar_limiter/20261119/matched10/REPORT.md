# Common-start scalar-limiter comparison

Completed 2026-11-19. **Both branches pass the registered short numerical-feasibility checks. The limited candidate fails the prospective residual-progress screen and is not promoted.** Neither branch qualifies a polar point or converged aerodynamic performance.

## Preregistered question and controls

Registration commit cc083114a4384e1d3aefeb882fc1e22b1c063fa9 was pushed and its remote SHA verified before execution. The prior read-only audit identified unrestricted second-order scalar reconstruction as a possible contributor to downstream transition residuals, without establishing a cause.

The serial NONE and VENKATAKRISHNAN branches start from identical copies of the protected native602 endpoint. Each runs exactly ten updates to lineage612. The only paired configuration difference is SLOPE_LIMITER_TURB. Scalar MUSCL remainsYES; physics, mesh, flow reconstruction, CFL200, FGMRES/LU_SGS, linear cap200 and tolerance1e-6 remain unchanged. This option affects both SST and LM reconstruction. Changing the scalar spatial operator means this is not a comparison at demonstrated equal accuracy.

The declared budget was600 seconds per branch, with the existing nonfinite/malformed and five-consecutive-inner-miss early guard. Any inner-target miss rejects feasibility even if fewer than five consecutive. Both workers finished their ten-update budgets; no extension was run.

## Feasibility and integrity

- Both branches have ten finite consecutive history records, fixed CFL200 and zero flow/SST/LM linear-target misses. Flow linear iterations span69-71 in each branch, below cap200.
- The control's first full history record exactly reproduces the previous isolated602-to603 export update, including its scalar residuals and forces.
- Both native inputs exactly match the protected source restart. Source config/history/native/wall/run/mesh and registered audit/export/replay identities remain unchanged.
- Both lineage612 endpoints pass the pinned native finite/sign and wall pressure/temperature checks. Final base files exactly equal their numbered native/wall copies. These checks do not establish full thermodynamic, mesh or physical validation.
- Maximum exported wall y+ is .2997274 in both branches. This one unconverged metric does not establish wall-resolution or mesh independence.

## Registered progress result

The screen uses the arithmetic mean of the last three log10 RMS records. Candidate transition-Re must be at least0.20 log units lower than control, while density and intermittency may each be no more than0.05 higher. These prospective engineering values triage this short experiment; they do not replace the original convergence thresholds or estimate physical error.

| Last-three mean log10 RMS | NONE | VENKATAKRISHNAN | Candidate minus control | Screen |
|---|---:|---:|---:|---|
| Density | -7.894445977 | -7.894446425 | -0.000000448 | Pass <=+0.05 |
| Intermittency | -6.306517077 | -5.711302439 | +0.595214638 | Fail <=+0.05 |
| Transition-Re | -1.849944763 | -1.384589919 | +0.465354844 | Fail <=-0.20 |

The scalar change immediately alters the discrete residual: first-update intermittency logRMS is-6.244976 for NONE versus-4.899515 for the limiter; transition-Re is-1.682019 versus-1.618425. The candidate is adjusting to a changed operator, so a larger residual does not directly prove larger physical error or that every longer limited solve would fail. Within the registered common-state ten-update budget, it supplies no evidence meeting the required progress screen.

Density and aerodynamic histories are almost coincident over this short interval. Last-three diagnostic mean CL is .5687672514 versus .5687674629, CD .01932151143 versus .01932151304 and CMz .07405184378 versus .07405189249. These are transient diagnostic summaries, not accepted aerodynamic outputs or optimization gains. Neither branch has the300 records needed for the original three-window stationarity screen, and the source endpoint already failed its full screen.

## Verification and evidence

Four focused tests pass: declared-only option changes and duplicate-option rejection; a prospective-screen fixture that rejects density deterioration; independent common-native/endpoint/archive checks; and an independent last-three progress calculation with no-release flags. paired_histories.png was rendered and visually inspected; all residual and force panels are readable. The figure shows solver updates, not physical time. Raw mesh files are ignored; compressed copies and native inputs/endpoints, configs, full histories, logs and run receipts are retained.

```powershell
python -m aero.e387_scalar_limiter_probe analyze output/e387_scalar_limiter/20261119/matched10
python -m unittest discover -s tests -p 'test_e387_scalar_limiter*.py' -v
python -m tools.plot_e387_scalar_limiter_probe output/e387_scalar_limiter/20261119/matched10
```

## Decision and remaining work

Keep the current NONE setting. Close this registered probe without automatically lengthening it or changing the acceptance criteria. Its negative result does not eliminate reconstruction effects globally, but scalar limiting has not demonstrated the intended short-run benefit at this state. It has also not resolved the trailing-edge density residual.

The next mechanism to investigate is the trailing-edge flow residual, including the observed alternating density/force evolution and its relation to local flow reconstruction and mesh geometry. A useful next study must distinguish numerical alternation from physical-time behavior and define a bounded discriminator before another solve; the current steady pseudo-time histories cannot establish physical oscillation. Do not declare a cause from the spatial snapshot or promote another setting based on a transient force value. Credible reference/actual-section polars, DMS qualification, unsteady wake validation and selected rotor CFD remain downstream. AC stays deferred.
