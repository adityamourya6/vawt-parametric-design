# Mathematical reproduction of the original helical blade

This reproduces one existing blade in its original rotor-part coordinates. It preserves the existing loft geometry, including its profile variation. It does not replace the geometry with a new constant-profile blade or an idealised airfoil.

## Files

| File | Purpose |
|---|---|
| `blade_equations.json` | Standalone definition of the two blade side surfaces: degrees, knot vectors, weights, control points and parameter domains. Coordinates are millimetres. |
| `blade_exact.igs` | Four trimmed faces for the isolated blade: two regenerated NURBS side surfaces plus the native end caps and trimming curves. Exact relative to the exported CAD definitions, subject to numerical representation. CAD import/sewing as a solid has not been tested. |
| `blade.stl` | Closed tessellated approximation for viewing; import with units set to millimetres. STL does not encode units. |
| `blade.obj` | Same mesh with decimal coordinates and explicit face connectivity. |
| `blade_preview.png` | Rendered surface and three parameter sections, visually inspected after generation. |
| `validation.json` | Numerical checks against the fresh rebuilt CAD export and mesh topology/refinement results. |

## Mathematical definition

For each patch, evaluate

`S(u,v) = sum_i sum_j [N_i,p(u) M_j,q(v) w_ij P_ij] / sum_i sum_j [N_i,p(u) M_j,q(v) w_ij]`.

The basis functions N and M are B-spline basis functions defined by the saved knot vectors. P are three-dimensional control points, and w are weights. Both side patches are bicubic (p=q=3). Patch 101 covers the first portion of the closed profile parameter and patch 63 the remainder. Read their exact domains from `parameter_bounds`; do not assume both u domains are 0..1. The second parameter v runs 0..1, from the upper to lower blade end. It is a surface parameter, not automatically a linear height fraction or arc-length fraction.

The Y axis is the shaft direction. The blade spans Y=0..410 mm. The first blade is not centred around its own bounding box; its coordinates retain its placement around the rotor shaft.

## Reproduce or query

From the project root, with NumPy, SciPy and Matplotlib installed:

```powershell
python reproduce_blade.py
```

This rebuilds the deliverables from the saved reference data without opening SolidWorks or modifying the native CAD files. It leaves the separate straight-NACA `generator.py` workflow unchanged.

Example Python query from the project root:

```python
from reproduce_blade import Blade
blade = Blade('output/mathematical_blade/blade_equations.json')
xyz_mm = blade.point(63, 0.75, 0.5)
print(xyz_mm)
```

The equation definition alone supports side-surface evaluation. Full rebuild and validation also use the original IGES trimming/end-cap data and the fresh reference export under `reports/helical_baseline`.

## Verification and limits

- 200 reproducible random parameter points were checked against an independently parsed fresh native CAD export; maximum deviation was approximately 1.73e-13 mm. This measures agreement with the exported mathematical representation, not physical manufacturing accuracy.
- The regenerated IGES was parsed again and its side-surface evaluations independently checked at the same points.
- Both longitudinal patch seams were checked at 1,001 parameter stations; maximum separation was approximately 1.18e-13 mm.
- The fine mesh has 80,400 vertices and 160,796 triangles. Every edge has two incident faces, orientations are consistent, and the Euler characteristic is 2.
- Refining the sampling grid from 101 to 201 stations in both directions changed mesh volume by approximately 0.02184%. The fine mesh volume is approximately 399,157.67 mm3. This is a numerical mesh estimate, not a certified native CAD mass-property measurement.
- Caps use concave-polygon triangulation rather than a fan. Self-intersection testing and native CAD-kernel solid validation have not been performed. Mesh refinement is not a rigorous global surface-error bound.

The current result is a reference-geometry reproduction. Optimiser controls, master-profile redesign and dependent arm/shaft generation remain separate implementation work.
