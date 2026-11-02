# Project checkpoints

## 2026-11-02 — Dependent three-profile placement rules

- Corrected the guide diameter transcription from 250 to 255 mm after direct native UI reinspection and independent sharp-corner checks. Updated metadata and regenerated reconstruction inputs/outputs without changing blade surface coefficients.
- Identified the shared R100/R170 sharp corner as the guide anchor at heights 0/205/410 mm and global angles 198/136.5/75 degrees.
- Added analytic local profile definitions and placement rules with height, radius, total twist, upper phase and additional profile rotation inputs.
- Verified source DXF round-trips, anchors and rigid shape preservation; generated curve-only twist examples. This does not yet build a new lofted blade solid.
- Identified the 98 mm dimension as D2@Sketch4 but have not decoded its exact native attachment references.
- Recorded a separate DXF-to-finished-loft-section screening discrepancy of approximately 0.23–0.41 mm. Its cause remains unresolved; profile-placement validation must not be represented as exact reconstruction of the final CAD contours.

## 2026-11-02 — Section-based baseline reconstruction (step 1)

- Added a high-dimensional blade input file containing 13 derived profile stations and the original spline basis, without the original surface control-point arrays.
- Added `build_helical_baseline.py` to recover the control grids by two linear solves and export the isolated baseline blade.
- Checked a separate 3,854-point grid against the fresh native CAD export: maximum numerical difference approximately 3.06e-13 mm.
- Verified closed oriented viewing-mesh topology and matching baseline mesh volume within floating-point rounding.
- Added independent cubic-polynomial recovery and rejection checks for invalid coordinates, translated baseline geometry and unsupported pitch metadata changes.
- This does not recreate the native three-sketch loft algorithm or implement optimiser-ready design controls. Native CAD solid validation remains outstanding.

## 2026-11-02 — Mathematical blade baseline

- Preserved the existing project code, reference CAD, presentations, extraction records and reports in commit d9b5ae4, pushed to GitHub by the user and tagged blade-math-baseline-v1. Earlier artifacts are historical work; they were not all revalidated during repository setup.
- Reproduced one original helical blade using its two extracted bicubic NURBS side surfaces.
- Added `reproduce_blade.py`, standalone equation coefficients, isolated trimmed-surface IGES, STL/OBJ previews and numerical validation.
- Checked 200 surface points against a fresh rebuilt native CAD export: maximum numerical difference approximately 1.73e-13 mm.
- Checked both longitudinal seams, mesh closure/orientation and grid-refinement volume change (approximately 0.02184%). Native IGES solid import/sewing and a rigorous global mesh-deviation bound remain unverified.
- Established a commit-and-push checkpoint workflow for each successful subsequent step.

Native sketch audit: verified sampled top/bottom joining splines against fresh IGES boundaries (maximum 0.000066 mm sampled distance); isolated 0.26-0.41 mm DXF spline discrepancy. DXF placement connector remains provisional; 98 mm attachment and native loft connectors unresolved. See BLADE_CONSTRUCTION_AUDIT.md.
