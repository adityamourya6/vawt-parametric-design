# Vertical Axis Windmill CAD Generator

[Ten complete direct-G1 supported rotors verified](output/supported_direct_study/summary1109/VERIFICATION.md): every accepted blade now completes rotor spacing, regenerated supports, native contact/nonoverlap, sampled interface coverage and whole-model envelope checks. The comparison report links all ten native multibody parts and records dimensions, blade spacing, volume and radial clearance. C07 remains excluded by its blade envelope rejection.

[All eleven frozen designs evaluated with the direct G1 pipeline](output/direct_surface_studies/directg1rest1109/VERIFICATION.md): the remaining nine models have been regenerated and verified. All eleven build and pass surface/smoothness checks; ten pass every recorded blade gate. C07 remains a correct fixed-envelope rejection. The report links every native model and retains the rejected candidate.

[C03 and default-input recovery: verified direct G1 surfaces](output/direct_surface_studies/directg1repeat1109/VERIFICATION.md). The same equation-driven pipeline now passes native validity, unchanged finished-body checks, smooth native joins and independent exported-surface checks for both cases, including a fresh repeat. Native solids are imported from generated STEP; parameter changes regenerate through Python. The historical default was also freshly reproduced within approximately 1e-9 mm and remains preserved.

[Illustrated parametric modeling report and regenerated eleven-case check](output/parametric_model_report/20261109/REPORT.md): explains which equations control each shape and documents the experimental nine-section method. All eleven native blades build, but none passes the new finished-body fidelity gate. These experimental surfaces are not promoted baseline replacements.

[Failure diagnosis and validation scope](output/helical_failure_audit/20261105/FAILURE_ANALYSIS.md): C03–C06 are native loft construction failures within approved inputs; C07 exceeds the fixed envelope. Controlled trials and finished-body fidelity limitations are documented; diagnostic alternatives are not accepted replacements.

[Mathematical equations and generation workflow](MATHEMATICAL_MODEL.md) documents all six design controls, fixed constraints, profile deformation, nonlinear twist, native lofting, support construction and validation equations.

[Ten-design bounds sweep and default baseline evaluation](output/helical_sweeps/20261105/EVALUATION.md): six complete geometric passes (default plus five sampled designs), four native loft failures and one outside-envelope blade. The report links all accepted native models and retained rejected diagnostics.

On `experiment/helical-design-controls`, the native builder accepts guide-radius, total-twist, nonlinear twist-distribution, section-scale and chord-normal thickness inputs. The baseline and six small perturbations rebuild as valid isolated blade solids; [trial results and limits](output/helical_control_trials/step01/VERIFICATION.md) include conservative radial bounds. R_max is fixed to the default blade's recorded enclosure, 137.9674914715258 mm; [the envelope assessment](output/helical_control_trials/step02/VERIFICATION.md) accepts four existing cases radially and rejects three. Blades-only 2/3/4-blade native rotors now pass body-copy, spacing, clearance and envelope checks; see [rotor evidence](output/helical_rotors/VERIFICATION.md). [Supported 2/3/4-blade nonlinear rotors](output/helical_supports/VERIFICATION.md) now pass native trim/contact, nonpenetration, radial and sampled joint-coverage checks; structural and CFD validation remain outstanding.

[Nonlinear twist implementation and results](output/helical_control_trials/step05/VERIFICATION.md) cover the quadratic guide law, signed trials and combined controls. The original a=0 helix baseline is preserved. The alternate spline-guide identity control has a measured roughly 0.006 mm loft representation difference; it is not an exact replacement for that baseline.

[Independent thickness trials](output/helical_control_trials/step04/VERIFICATION.md) verify 0.98/1.02 input-sketch t/c multipliers while preserving chord and the guide anchor. The 0.8 loft failure and 1.2 radius rejection are retained. The affine map also scales camber relative to the fixed chord line; the full preliminary range is not certified.

A [combined radius/twist/scale trial](output/helical_control_trials/step03/VERIFICATION.md) now also passes native and radial gates with 0.151427 mm conservative clearance. Its saved model is [param03coupled](output/native_loft_reconstruction/param03coupled/reconstructed_blade.SLDPRT).

The helical blade has now also been rebuilt as a fresh native SolidWorks guided loft from three recovered profiles. [Run14 verification](output/native_loft_reconstruction/run14/VERIFICATION.md) documents one solid with zero reported body faults and a sampled maximum surface difference of approximately 1e-9 mm against the preserved fresh-CAD export. Create a new baseline run with `python tools/run_native_loft.py --build-loft run15` while SolidWorks is running, then compare it with `python tools/compare_native_loft.py run15`. Use a new run name each time. Optimiser-ready parameter changes and support reconstruction remain outstanding.

The original helical CAD blade can now be reproduced mathematically with `python reproduce_blade.py`. See [the helical blade deliverables and verification](output/mathematical_blade/README.md). This is separate from the straight NACA generator described below.

Stage 1 of the new helical generator reconstructs that baseline from section samples with `python build_helical_baseline.py build`. See [the section-based reconstruction and its limits](output/section_reconstruction_baseline/README.md). Low-dimensional design controls are not implemented yet.

Three-profile placement rules are now available through `python profile_placement.py`; see [anchor recovery and twist examples](output/profile_placement/README.md). This controls the section curves, not a complete blade solid. Reinspection corrected the helix diameter to 255 mm (radius 127.5 mm).

Parameter-driven reconstruction of the published three-blade Raciti Castelli H-Darrieus wind turbine. The first milestone is a repeatable SolidWorks blade-geometry build from a parameter file. Shaft, hub, and struts are listed in the parameter specification but are not yet generated.

## Quick start

```powershell
cd 'C:\Projects\vertical axis windmill cad generator'
python generator.py validate designs\castelli_baseline.json
python generator.py build designs\castelli_baseline.json
python generator.py build designs\variant_2blade.json
```

The build command requires SolidWorks and `pywin32`. It creates a native `.SLDPRT`, a `.STEP`, and a copy of the exact input JSON under `output\<design_id>\`. The builder creates a new part from each JSON file; the blade profiles are generated by code rather than linked to SolidWorks global variables in the saved part. Do not treat the initial blade-only model as an exact copy of the experimental assembly.

The blade outline is now a single smooth interpolating spline around the nose, with a short straight closing edge at the trailing edge. Automatic sketch snapping is bypassed. Every build samples the actual CAD curves against the requested NACA section and checks the solid count and high-accuracy blade volumes before export. Measurements are saved in `geometry_checks.json`. The default sampled profile tolerance is 0.005 mm, adjustable using `profile_tolerance_mm` in the design JSON. These are geometric checks; they do not establish CFD mesh independence or experimental validation.

## Corrected models

The original line-based files in `output/castelli_baseline` and `output/variant_2blade` have been preserved for comparison. Use the rebuilt smooth files:

- [Castelli baseline](output/corrected/castelli_baseline/castelli_baseline_smooth.SLDPRT)
- [Two-blade variant](output/corrected/variant_2blade/variant_2blade_smooth.SLDPRT)
- [Measured before/after sections](reports/airfoil_comparison.png)

To reproduce these corrected exports without clashing with an original part open in SolidWorks:

```powershell
python generator.py build designs\castelli_baseline.json --output-root output\corrected --file-suffix _smooth
python generator.py build designs\variant_2blade.json --output-root output\corrected --file-suffix _smooth
```

The first builder used individual `CreateLine` segments with automatic sketch inference enabled. Inspection of the saved baseline confirmed deviations up to 1.47 mm on blade 1 and 0.72 mm on blade 2; blade 3's sampled points were correct. See the [SOLIDWORKS line API](https://help.solidworks.com/2013/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISketchManager~CreateLine.html) for the `AddToDB` behavior that avoids inference. The corrected [spline API](https://help.solidworks.com/2018/english/api/sldworksapi/SOLIDWORKS.Interop.sldworks~SOLIDWORKS.Interop.sldworks.ISketchManager~CreateSpline2.html) adds curves directly to the geometry database.

See [PARAMETERS.md](PARAMETERS.md) for the parameter inventory and source status.
