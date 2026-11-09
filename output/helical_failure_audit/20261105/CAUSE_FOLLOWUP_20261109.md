# Loft failure: causal follow-up

The confirmed trigger is the **combination of the original section thinning and twist settings in the current native surface-loft construction**. All four frozen cases fail; keeping their original thinning and reducing only total twist to 90 degrees makes all four build. Keeping original twist and changing only thickness multiplier to 0.9999 or 1.0001 also makes all four build. This establishes conditional causes for these cases, not a universal thickness or twist threshold.

## New native experiments

67 serial trials, with immutable original inputs and saved diagnostic parts:

| Campaign | Trials | Result |
|---|---:|---|
| `seams1109` | 15 | C01 succeeds for both alternate profile selection points with guide, and one without guide. C03 succeeds only for the alternate no-guide selection. Other failures remain. |
| `influence1109` | 15 | C01 succeeds in all three modes. C03 succeeds for the second alternate no-guide selection; C04–C06 do not. Guide influence arguments 1 and 2 do not rescue any failed case. |
| `surface1109` | 10 | C01 produces one zero-fault sheet with and without guide. C03–C06 produce no sheets in either mode. |
| `sides1109` | 15 | C01 produces a zero-fault sheet when each of the three corresponding native segment indices is lofted separately. C03–C06 produce no sheets for any segment index. |
| `near_identity_controls.json` | 12 | All succeed: for each failed case change only thickness to 0.9999, thickness to 1.0001, or total twist to 90 degrees. |

All 12 changed-parameter controls retain the same rational/cubic profile family and 101-node spline guide family. Their native builder checks include rebuilt single solid, zero body faults, positive volume, input-curve fidelity, guide fidelity and connector landmarks. They have not been accepted for radial envelope, full rotor/support geometry or finished-body fidelity. Inputs are separately named under `designs/helical_failure_controls_20261109`; original studies are untouched.

## What this isolates

1. Failure can occur while creating the lateral surface, before solid end-cap formation. It is not explained solely by capping or closing a volume: the closed-profile surface trials also fail.
2. Failure is not limited to sewing the three profile sides together. Individual open-segment surface lofts fail too. This uses the documented surface-loft API, not an assertion that both APIs follow identical internal algorithms.
3. The problem is not exclusive to the exact unit-thickness representation. Rational profiles at 0.9999 and 1.0001 both succeed, whereas the original more-thinned profiles fail at their original twist.
4. C03 has a reproducible dependence on profile selection location when no guide is selected. Successful connector landmarks still match the intended landmarks within approximately 3e-10 mm. This supports sensitivity to loft initialization/synchronization, **not proof of crossed connectors**. Adding the guide still fails for both alternate selection locations.
5. C04–C06 remain unresolved at their original geometry. Previous evidence of valid native extrusions and alternative feasible radial interpolations still applies.

## Limit of the conclusion

The observed construction failure is causally linked to the thinning/twist combination, with an additional selection-location sensitivity demonstrated in C03. The exact internal kernel mechanism—such as a singular surface parameterization, failed approximation, or local surface intersection—has **not** been exposed by these APIs. No returned failed-feature handle exists from which to retrieve that mechanism. These possible explanations remain hypotheses.

Therefore the defensible explanation is: **the current automatic loft construction cannot reliably interpolate these deformed, twisted profiles, even though the profile regions are valid and other geometric constructions are feasible**. Do not claim all thinner profiles fail, that the approved bounds are mathematically invalid, or that a vendor bug has been proven.

Next implementation work should explicitly control surface correspondence and check finished-body fidelity. Reducing twist or increasing thickness is a diagnostic workaround that changes the requested geometry, not a production repair. No baseline, limits or original acceptance results changed.

## Reproduce

Use a new alphanumeric `--batch` name; never overwrite archived trials. Run native operations serially.

```powershell
python tools/audit_helical_loft_failures.py --cases doe1105c01 doe1105c03 doe1105c04 doe1105c05 doe1105c06 --modes seam1 seam2 seam1NoGuide --batch newseams
python tools/audit_helical_loft_failures.py --cases doe1105c01 doe1105c03 doe1105c04 doe1105c05 doe1105c06 --modes seam2NoGuide influence1 influence2 --batch newinfluence
python tools/audit_helical_loft_failures.py --cases doe1105c01 doe1105c03 doe1105c04 doe1105c05 doe1105c06 --modes surface surfaceNoGuide --batch newsurface
python tools/audit_helical_loft_failures.py --cases doe1105c01 doe1105c03 doe1105c04 doe1105c05 doe1105c06 --modes side0 side1 side2 --batch newsides
```

`tools/audit_loft_near_identity.py` creates the frozen November 9 control names and refuses existing input folders. Its saved outputs are the replay evidence; change campaign names before a fresh independent rerun.

For surface modes, `InsertLoftRefSurface2` returns void: `feature_created: null` is intentional. Read `surface_created`, `sheet_body_count` and `sheet_fault_counts`; `valid_single_native_solid: false` distinguishes a sheet diagnostic from an accepted solid.

References: [surface loft API and selection marks](https://help.solidworks.com/2022/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IModelDoc2~InsertLoftRefSurface2.html); [loft synchronization](https://help.solidworks.com/2025/English/SolidWorks/sldworks/c_Loft_Synchronization_Overview.htm). These describe available controls, not a diagnosis of these saved models.
