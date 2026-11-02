# Stage 1: section-based baseline reconstruction

The generator reads `designs/helical_blade_baseline.json`, reconstructs the two side surfaces from section-coordinate samples, and exports the current blade without changing its design.

The input does **not** contain the original surface control-point arrays. It contains samples at 13 spanwise stations plus the original cubic spline basis. The 13 stations are derived from the finished reference surface; they are not the three original SolidWorks sketches. This preserves the native interpolation rather than assuming a new three-section loft will produce the same shape.

For this baseline all NURBS weights are one. The surface samples satisfy `Q = Bu P Bv^T`. Two linear solves recover the control grid P. The resulting cubic B-spline surface is then evaluated and compared with the independently parsed fresh CAD export at a separate grid of 3,854 points. Some end/boundary points necessarily coincide with reconstruction samples; the comparison grid is not the input collocation grid.

## Rebuild

From the project root:

```
python build_helical_baseline.py build
python tools/verify_section_reconstruction.py
```

The extraction command `python build_helical_baseline.py extract` regenerates the input from the frozen mathematical reference. It should not be used to overwrite deliberate future design inputs.

## Outputs

- `blade_equations.json`: recovered control points, knots and weights.
- `blade_exact.igs`: isolated trimmed blade surfaces; native end caps and trim definitions retained.
- `blade.stl`, `blade.obj`: closed viewing mesh in millimetres.
- `blade_preview.png`: visually inspected preview.
- `validation.json`: provenance, numerical errors, topology and baseline mesh-volume comparison.
- `input.json`: copy of the input used for this build.

## Results

Maximum sampled CAD-surface difference: approximately 3.06e-13 mm. The reconstructed viewing mesh is closed, consistently oriented and matches the earlier baseline mesh volume within floating-point rounding. This volume agreement is between two reconstructions using the same mesh sampler, not a comparison with native CAD mass properties.

An independent known cubic polynomial is also reconstructed away from its sample nodes. Rejection checks cover non-finite coordinates, a 5 mm translated blade falsely labelled as the baseline, and an unsupported metadata-only pitch change.

## Scope

This step provides a reproducible high-dimensional input-to-geometry pipeline. It does not recreate the SolidWorks three-sketch loft algorithm and does not yet expose independent chord/radius/twist controls. Height and helix fields are verified source metadata; changing them is rejected at this stage.

Native CAD import/sewing, native volume comparison, rigorous global surface-deviation bounds and self-intersection checks remain outside the completed checks. The next implementation step is a separately validated deformation/design-control layer, with any changed geometry exported using appropriate regenerated end caps and trims.
