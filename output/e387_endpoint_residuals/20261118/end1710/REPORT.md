# Endpoint residual export and normalization audit

Date: 2026-11-18. One isolated diagnostic update from each protected lineage-1710 endpoint of the completed CFL 2/5 comparison. Each probe advances a copied state once; original cases, histories, native and wall files remain unchanged. Only iteration budget and output request differ from each source. No reference geometry or physical setting changes.

## Identity and storage stage

The pinned executable completes one finite record per probe. Source native copies match the endpoint hashes, and unique volume-to-mesh mappings cover all175775 nodes. Decompressed mesh and nodal-area identities are verified. Compressed VTK exports retain full-data hashes; ignored raw VTK/mesh copies can be reconstructed from their archives.

source_audit.json pins five official SU2 v8.6.0 source files and bounded excerpts. Output readers obtain stored LinSysRes values; implicit preparation forms the RHS and accumulates RMS before the linear solve and solution update. Solution/primitive output readers can access differently staged quantities. The fields must not be treated as a fresh, simultaneous residual recomputation at every updated dumped variable. Tagged-source correspondence is not independent binary-build equivalence.

## Observed raw norm agreement

For each probe and each density/intermittency/transition-Re field, log10(sqrt(sum R_i^2/N)) agrees with that same probe history within6.85e-9. The inherited comparison tolerance is1e-6; no fitted rescaling or modified acceptance threshold is used. All six fields therefore support localization of this serial monitored raw norm.

| Share of raw squared residual downstream (x > 1.2) | CFL 2 | CFL 5 |
|---|---:|---:|
| Density |29.73%|34.43%|
| Intermittency |97.35%|97.95%|
| Transition Reynolds number |94.53%|83.91%|

Near-airfoil density contributions are69.82%/65.42%. Largest raw transition-Re residuals occur near x2.9-3.8. Intermittency hotspots extend farther downstream, including near x27 in the CFL2 probe. These locations identify contributions, not the cause of nonconvergence or a mesh/domain defect.

## Alternative normalizations

The additional diagnostics are sqrt(sum (R/A)^2/N) and sqrt(sum R^2/A / sum A), where A is a reconstructed nodal dual area. The latter assigns about99.49%/99.52% of intermittency and95.89%/98.40% of transition-Re squared norm to the near-airfoil region. Dividing by small nodal areas changes the question answered. These alternatives have no adopted release threshold and do not override the raw history/force screen. Assigned regional nodal areas are not clipped control-volume intersections; none of these norms measures physical error.

## Decision and bounded next test

Both near-airfoil and downstream behavior remain relevant. Existing factor1/2 evidence showed reduced scalar residuals with negligible force-trace differences; the current raw transition residual is largely downstream. Register a short20-update shared scalar-step factor1/4 test from the same CFL2 lineage1710 state, keeping flow CFL2, cap80, tolerance1e-6 and physics fixed. This tests scalar numerical relaxation, affects both SST and LM, and cannot establish a root cause or resolve force drift by assumption. Require source identity, finite/sign endpoints, unchanged targets, automatic guards and matched histories. No coefficient or setting is promoted from a short test.

## Verification

Three focused tests pass: analytic norm/localization checks including normalization mismatch rejection, output-only configuration changes, and six-field RMS/source-provenance/non-promotion checks. The normalization comparison plot was visually inspected. Protected source hashes are unchanged. Physical validation, qualified coefficients and actual-design eligibility remain false/null.
