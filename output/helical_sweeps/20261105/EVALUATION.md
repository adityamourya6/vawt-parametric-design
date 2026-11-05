# Native bounds sweep: geometric evaluation

Ten frozen sampled designs plus the separately rebuilt original default baseline. The five continuous controls span both approved endpoints; blade counts are balanced across 2/3/4. Full pipeline means native blade, radial gate, blade replication, regenerated supports and sampled joint coverage all pass.

**Results:** 11 cases attempted, 7 native blade solids and 6 complete geometric passes. Native construction failures: 4. Outside-envelope blades: 1. Cases awaiting a terminal evaluation: 0.

![Frozen parameter coverage and geometric gate outcomes](overview.png)

| Case | R mm | Phi deg | a | Scale | k_t | N | Blade | Radius | Rotor | Supports | Coverage | Overall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | --- | --- | --- | --- |
| doe1105base | 127.5 | 123 | 0 | 1 | 1 | 3 | Pass | inside_conservative_bound | Pass | Pass | Pass | pass |
| doe1105c01 | 125 | 120 | 0.1 | 1.02 | 1.02 | 3 | Pass | inside_conservative_bound | Pass | Pass | Pass | pass |
| doe1105c02 | 121.11 | 150 | 0.044444 | 0.84444 | 1.1111 | 4 | Pass | inside_conservative_bound | Pass | Pass | Pass | pass |
| doe1105c03 | 116.67 | 130 | 0.31111 | 0.93333 | 0.8 | 2 | Fail | not_evaluated | - | - | - | failed_or_rejected |
| doe1105c04 | 118.89 | 103.33 | -0.31111 | 1.1556 | 0.84444 | 3 | Fail | not_evaluated | - | - | - | failed_or_rejected |
| doe1105c05 | 110 | 136.67 | -0.044444 | 1.1111 | 0.88889 | 3 | Fail | not_evaluated | - | - | - | failed_or_rejected |
| doe1105c06 | 112.22 | 123.33 | -0.22222 | 0.8 | 0.93333 | 3 | Fail | not_evaluated | - | - | - | failed_or_rejected |
| doe1105c07 | 123.33 | 96.667 | 0.22222 | 1.2 | 1.2 | 2 | Pass | outside | - | - | - | failed_or_rejected |
| doe1105c08 | 114.44 | 143.33 | -0.13333 | 1.0667 | 1.1556 | 2 | Pass | inside_conservative_bound | Pass | Pass | Pass | pass |
| doe1105c09 | 127.78 | 90 | 0.4 | 0.88889 | 1.0667 | 4 | Pass | inside_conservative_bound | Pass | Pass | Pass | pass |
| doe1105c10 | 130 | 110 | -0.4 | 0.97778 | 0.97778 | 4 | Pass | inside_conservative_bound | Pass | Pass | Pass | pass |

## Verified supported-rotor deliverables

| Case | Blades | Solid bodies | Conservative radial clearance (mm) | Native CAD | IGES |
| --- | ---: | ---: | ---: | --- | --- |
| doe1105base | 3 | 10 | 0.010084578 | [SLDPRT](../../helical_supports/doe1105base/rotor_supported.SLDPRT) | [IGES](../../helical_supports/doe1105base/rotor_supported.igs) |
| doe1105c01 | 3 | 10 | 0.818191853 | [SLDPRT](../../helical_supports/doe1105c01/rotor_supported.SLDPRT) | [IGES](../../helical_supports/doe1105c01/rotor_supported.igs) |
| doe1105c02 | 4 | 13 | 9.080846283 | [SLDPRT](../../helical_supports/doe1105c02/rotor_supported.SLDPRT) | [IGES](../../helical_supports/doe1105c02/rotor_supported.igs) |
| doe1105c08 | 2 | 7 | 8.583343602 | [SLDPRT](../../helical_supports/doe1105c08/rotor_supported.SLDPRT) | [IGES](../../helical_supports/doe1105c08/rotor_supported.igs) |
| doe1105c09 | 4 | 13 | 0.470448201 | [SLDPRT](../../helical_supports/doe1105c09/rotor_supported.SLDPRT) | [IGES](../../helical_supports/doe1105c09/rotor_supported.igs) |
| doe1105c10 | 4 | 13 | 0.176003223 | [SLDPRT](../../helical_supports/doe1105c10/rotor_supported.SLDPRT) | [IGES](../../helical_supports/doe1105c10/rotor_supported.igs) |

## Per-case evidence

### doe1105base

Strict sampled blade reproduction: pass, maximum surface difference 9.99996530027e-10 mm. Default supports are newly trimmed; full original-support reproduction is not claimed.

Blade radius: sampled 137.953627153 mm, conservative upper 137.957405893 mm. Fixed limit: 137.967491472 mm.

Supported rotor: 10 solids, conservative radial clearance 0.010084578 mm.

Coverage: 12 interfaces, 1212 native points; minimum fine projected coverage 99.995710%.

[native_loft_reconstruction/reconstructed_blade.SLDPRT](../../native_loft_reconstruction/doe1105base/reconstructed_blade.SLDPRT), [native_loft_reconstruction/reconstructed_blade.igs](../../native_loft_reconstruction/doe1105base/reconstructed_blade.igs), [native_loft_reconstruction/comparison.json](../../native_loft_reconstruction/doe1105base/comparison.json), [helical_rotors/rotor.SLDPRT](../../helical_rotors/doe1105base/rotor.SLDPRT), [helical_supports/rotor_supported.SLDPRT](../../helical_supports/doe1105base/rotor_supported.SLDPRT), [helical_supports/rotor_supported.igs](../../helical_supports/doe1105base/rotor_supported.igs), [helical_supports/coverage.json](../../helical_supports/doe1105base/coverage.json)

### doe1105c01

Blade radius: sampled 137.145573788 mm, conservative upper 137.149298618 mm. Fixed limit: 137.967491472 mm.

Supported rotor: 10 solids, conservative radial clearance 0.818191853 mm.

Coverage: 12 interfaces, 1212 native points; minimum fine projected coverage 99.995693%.

[native_loft_reconstruction/reconstructed_blade.SLDPRT](../../native_loft_reconstruction/doe1105c01/reconstructed_blade.SLDPRT), [native_loft_reconstruction/reconstructed_blade.igs](../../native_loft_reconstruction/doe1105c01/reconstructed_blade.igs), [helical_rotors/rotor.SLDPRT](../../helical_rotors/doe1105c01/rotor.SLDPRT), [helical_supports/rotor_supported.SLDPRT](../../helical_supports/doe1105c01/rotor_supported.SLDPRT), [helical_supports/rotor_supported.igs](../../helical_supports/doe1105c01/rotor_supported.igs), [helical_supports/coverage.json](../../helical_supports/doe1105c01/coverage.json)

### doe1105c02

Blade radius: sampled 128.881506161 mm, conservative upper 128.886644188 mm. Fixed limit: 137.967491472 mm.

Supported rotor: 13 solids, conservative radial clearance 9.080846283 mm.

Coverage: 16 interfaces, 1616 native points; minimum fine projected coverage 99.995769%.

[native_loft_reconstruction/reconstructed_blade.SLDPRT](../../native_loft_reconstruction/doe1105c02/reconstructed_blade.SLDPRT), [native_loft_reconstruction/reconstructed_blade.igs](../../native_loft_reconstruction/doe1105c02/reconstructed_blade.igs), [helical_rotors/rotor.SLDPRT](../../helical_rotors/doe1105c02/rotor.SLDPRT), [helical_supports/rotor_supported.SLDPRT](../../helical_supports/doe1105c02/rotor_supported.SLDPRT), [helical_supports/rotor_supported.igs](../../helical_supports/doe1105c02/rotor_supported.igs), [helical_supports/coverage.json](../../helical_supports/doe1105c02/coverage.json)

### doe1105c03

Stopped at **create_loft**: Guided loft failed.

[Rejected diagnostic part](../../native_loft_reconstruction/doe1105c03/failed_trial.SLDPRT), [native_loft_reconstruction/failure.json](../../native_loft_reconstruction/doe1105c03/failure.json)

### doe1105c04

Stopped at **create_loft**: Guided loft failed.

[Rejected diagnostic part](../../native_loft_reconstruction/doe1105c04/failed_trial.SLDPRT), [native_loft_reconstruction/failure.json](../../native_loft_reconstruction/doe1105c04/failure.json)

### doe1105c05

Stopped at **create_loft**: Guided loft failed.

[Rejected diagnostic part](../../native_loft_reconstruction/doe1105c05/failed_trial.SLDPRT), [native_loft_reconstruction/failure.json](../../native_loft_reconstruction/doe1105c05/failure.json)

### doe1105c06

Stopped at **create_loft**: Guided loft failed.

[Rejected diagnostic part](../../native_loft_reconstruction/doe1105c06/failed_trial.SLDPRT), [native_loft_reconstruction/failure.json](../../native_loft_reconstruction/doe1105c06/failure.json)

### doe1105c07

Stopped at **blade_gate**: envelope_outside.

Blade radius: sampled 145.800384407 mm, conservative upper 145.803487340 mm. Fixed limit: 137.967491472 mm.

[native_loft_reconstruction/reconstructed_blade.SLDPRT](../../native_loft_reconstruction/doe1105c07/reconstructed_blade.SLDPRT), [native_loft_reconstruction/reconstructed_blade.igs](../../native_loft_reconstruction/doe1105c07/reconstructed_blade.igs)

### doe1105c08

Blade radius: sampled 129.381130323 mm, conservative upper 129.384146870 mm. Fixed limit: 137.967491472 mm.

Supported rotor: 7 solids, conservative radial clearance 8.583343602 mm.

Coverage: 8 interfaces, 808 native points; minimum fine projected coverage 99.995766%.

[native_loft_reconstruction/reconstructed_blade.SLDPRT](../../native_loft_reconstruction/doe1105c08/reconstructed_blade.SLDPRT), [native_loft_reconstruction/reconstructed_blade.igs](../../native_loft_reconstruction/doe1105c08/reconstructed_blade.igs), [helical_rotors/rotor.SLDPRT](../../helical_rotors/doe1105c08/rotor.SLDPRT), [helical_supports/rotor_supported.SLDPRT](../../helical_supports/doe1105c08/rotor_supported.SLDPRT), [helical_supports/rotor_supported.igs](../../helical_supports/doe1105c08/rotor_supported.igs), [helical_supports/coverage.json](../../helical_supports/doe1105c08/coverage.json)

### doe1105c09

Blade radius: sampled 137.494011918 mm, conservative upper 137.497042270 mm. Fixed limit: 137.967491472 mm.

Supported rotor: 13 solids, conservative radial clearance 0.470448201 mm.

Coverage: 16 interfaces, 1616 native points; minimum fine projected coverage 99.995714%.

[native_loft_reconstruction/reconstructed_blade.SLDPRT](../../native_loft_reconstruction/doe1105c09/reconstructed_blade.SLDPRT), [native_loft_reconstruction/reconstructed_blade.igs](../../native_loft_reconstruction/doe1105c09/reconstructed_blade.igs), [helical_rotors/rotor.SLDPRT](../../helical_rotors/doe1105c09/rotor.SLDPRT), [helical_supports/rotor_supported.SLDPRT](../../helical_supports/doe1105c09/rotor_supported.SLDPRT), [helical_supports/rotor_supported.igs](../../helical_supports/doe1105c09/rotor_supported.igs), [helical_supports/coverage.json](../../helical_supports/doe1105c09/coverage.json)

### doe1105c10

Blade radius: sampled 137.788522974 mm, conservative upper 137.791487248 mm. Fixed limit: 137.967491472 mm.

Supported rotor: 13 solids, conservative radial clearance 0.176003223 mm.

Coverage: 16 interfaces, 1616 native points; minimum fine projected coverage 99.995727%.

[native_loft_reconstruction/reconstructed_blade.SLDPRT](../../native_loft_reconstruction/doe1105c10/reconstructed_blade.SLDPRT), [native_loft_reconstruction/reconstructed_blade.igs](../../native_loft_reconstruction/doe1105c10/reconstructed_blade.igs), [helical_rotors/rotor.SLDPRT](../../helical_rotors/doe1105c10/rotor.SLDPRT), [helical_supports/rotor_supported.SLDPRT](../../helical_supports/doe1105c10/rotor_supported.SLDPRT), [helical_supports/rotor_supported.igs](../../helical_supports/doe1105c10/rotor_supported.igs), [helical_supports/coverage.json](../../helical_supports/doe1105c10/coverage.json)

## Interpretation and limits

Inputs are coupled: a failed case does not identify a single failing parameter or a feasible interval. Construction failures are preserved as diagnostics. Downstream stages are skipped when the source blade is not accepted. Native generation errors, outside-envelope rejections, support failures and unassessed coverage must not be conflated. Four exact knot-insertion rounds tighten the radius bound while retaining the same fixed limit and numerical guards. Dense guide sampling now runs read-only in the native process with unchanged parameters/tolerances; a same-live-guide parity control is recorded in `transport_parity/`.

During later downstream cases, a guarded temporary [SOLIDWORKS automation batch setting](https://help.solidworks.com/2024/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISldWorks~CommandInProgress.html) reduces application update overhead. It changes no geometry or acceptance criteria; its restoration is recorded in `cad_batch_mode.json`.

These are geometric checks, not CFD, structural strength, manufacturing tolerance or performance predictions. The native source baseline and previously accepted outputs remain unchanged. See `results.json` for per-case source/output fingerprints and `cases/` for commands, logs and cleanup records.
