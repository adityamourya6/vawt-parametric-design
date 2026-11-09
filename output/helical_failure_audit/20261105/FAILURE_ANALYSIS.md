# Failed-design investigation

[November 9 causal follow-up](CAUSE_FOLLOWUP_20261109.md) records 67 additional native trials isolating the thinning/twist interaction, surface-stage failure and C03 selection-location sensitivity.

Completed 2026-11-07. Original study: [evaluation](../../helical_sweeps/20261105/EVALUATION.md). Original outcomes and approved bounds remain unchanged.

## Diagnosis

All five rejected cases are inside the approved independent input ranges. Input bounds alone do not guarantee that every coupled combination can be built or fits the derived envelope.

| Case | Classification | Evidence |
|---|---|---|
| C03 | Current native-loft construction limitation | Valid individual profiles; three-profile loft fails; both two-profile spans build |
| C04 | Current native-loft construction limitation | Valid individual profiles; three-profile loft fails; both two-profile spans build |
| C05 | Current native-loft construction limitation | Valid individual profiles; upper two-profile span also fails |
| C06 | Current native-loft construction limitation | Valid individual profiles; upper two-profile span also fails |
| C07 | Correct derived-envelope rejection | Valid native blade; sampled radius 145.800384407 mm exceeds fixed 137.967491472 mm limit |

The four construction failures are failures of the current generator/native solver recipe, rather than input-range rejection. This does not identify a vendor-internal defect or prove those intended shapes impossible. No unchanged failed case has been recovered and accepted for production.

## Controlled evidence

- [Independent extrusions](extrusions/summary.json): all three profiles in C01 and C03–C06 independently extrude into zero-fault native solids (15 total). Open or collapsed profile regions are not the explanation.
- `serial2/`: six serial loft modes per case: original repeat, reversed order, tangency disabled, nonrational output, guide removed, and contour selection. C01 succeeds in all six; C03–C06 fail in all six. Full active-document paths and source fingerprints are recorded in each `probe.json`.
- `pairs/`: C01, C03 and C04 build both upper and lower spans, with and without the guide. C05 and C06 build the lower span but fail the upper span, with and without the guide.
- [One-parameter controls](parameter_controls.json): setting only thickness multiplier to 1.0 creates native solids for all four failures. Setting only twist distribution to zero succeeds for C04/C06 and still fails for C03/C05. Other design parameters remain fixed. The spline guide family is retained even at zero distribution; rational profile representation is retained at unit thickness. These controls change geometry and are not recovered originals or full rotor/envelope acceptances. C10 already passes the original study with thickness below 1.0, so a blanket ban on thinning is unsupported.
- [Constructive geometric analysis](constructive_geometry.json): positive affine determinants, closed positive-weight profiles and rational-span star-shape checks support an alternative positive radial interpolation through the original profiles and analytic guide. Conservative radius bounds for C03–C06 are respectively 121.543449244, 134.424381509, 126.942985357 and 115.556993021 mm. This is numerical constructive feasibility evidence, not the prescribed native loft, formal interval proof or native CAD validation.
- The diagnostic nonrational cubic input approximation passes dense input-curve checks but still fails C03 native loft creation. It is explicitly blocked from production candidate acceptance.

## Finished-body fidelity limitation

`joined2/` contains diagnostic unions of the two guided spans for C03/C04. Each is one zero-fault native solid, with conservative radial upper bounds 127.213669069 and 134.487713591 mm. They are **not accepted repairs**: sampled guide-to-body residuals reach 0.012311037 and 0.016188861 mm; profile-to-body residuals reach 0.000771532 and 0.000896420 mm. Midspan smoothness and the original three-profile interpolation are not certified.

[Independent IGES surface projections](boundary_projection_crosscheck.json) corroborate those residuals. The original accepted C01 positive control also shows sampled finished-body residuals of approximately 0.004567410 mm for its guide and 0.001038612 mm for its profiles. These are local numerical projections onto supporting surface patches, not a global trimmed-surface distance certificate.

The existing 1e-4 mm guide gate measures the native input guide against its analytic law and anchors. The profile gate measures native input sketches. Neither certifies finished-loft boundary fidelity at those tolerances. Strict default reference reproduction remains evidence of reproducing the saved native baseline. Historical study passes remain passes of their recorded gates; they must not be described as full analytic boundary-fidelity certification.

## Reproduction and exclusions

Audit tools are under `tools/audit_*.py`, `tools/analyze_helical_failure_geometry.py`, `tools/check_failure_boundary_projections.py` and `tools/audit_recovered_loft_boundary.swb`. Native operations must run serially against the explicitly activated document. Batch automation state is restored after operations. The optional explicit application handle in guide sampling avoids a running-object-table lookup; it does not explain the original loft failures.

Authoritative evidence is `serial2`, `pairs`, `extrusions`, `joined2`, the contour inventory and the three analysis/control JSON files. Earlier local `context`, root `doe1105c*` and `joined` pilot folders are excluded: some pilots overlapped active-document operations or stopped on diagnostic API/macro errors. They are not recovery evidence. Original failed parts and native reference inputs are preserved.

The next implementation step is a more robust loft construction with explicit finished-body fidelity and span-smoothness gates. Keep the current radius limit and original bounds pending controlled validation; do not promote the diagnostic split-span bodies automatically. CFD, structural and physical validation remain outside this audit.

## API references

- [Native loft options](https://help.solidworks.com/2018/english/api/sldworksapi/SOLIDWORKS.Interop.sldworks~SOLIDWORKS.Interop.sldworks.IFeatureManager~InsertProtrusionBlend2.html)
- [GetCreateFeatureErrors scope](https://help.solidworks.com/2026/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IFeatureManager~GetCreateFeatureErrors.html): documented for Mate Controller; not used to invent a loft error code when no feature is returned.
- [Face closest point](https://help.solidworks.com/2025/english/api/sldworksapi/SOLIDWORKS.Interop.sldworks~SOLIDWORKS.Interop.sldworks.IFace2~GetClosestPointOn.html)
