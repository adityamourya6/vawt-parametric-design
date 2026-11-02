# Helical baseline extraction — initial measurement log

**Superseded by `EXTRACTION_REPORT.md`.** Exact surface and assembly exports have since succeeded through the SOLIDWORKS UI. In particular, 410 mm is the original extrusion length and blade span; the current rotor part extends axially 560 mm including the lower shaft extension. The complete rotating envelope diameter is approximately 275.91 mm, distinct from the 250 mm construction helix diameter.

Source: `output/verified_assembly/vawt_verified.SLDPRT`.
Read through native SOLIDWORKS feature PropertyManagers on 2026-11-01. Feature editors were cancelled; no CAD save was performed.

## Newly inspected values

| Quantity | Value | Evidence / qualification |
|---|---:|---|
| Shaft extrusion length | 410 mm | Boss-Extrude1, blind extrusion |
| Helix height | 410 mm | Helix/Spiral1, defined by Height and Pitch |
| Helix pitch | 1200 mm/revolution | Constant-pitch mode |
| Helix starting angle | 15 degrees | Feature PropertyManager; CAD construction convention |
| Helix direction | Clockwise | Feature PropertyManager; Reverse direction also checked |
| Helix taper | Disabled | Taper Helix unchecked |
| Construction helix diameter | 250 mm | On-screen helix callout; not a measurement of the complete outer blade envelope |
| Derived helix turns | 0.3416666667 | 410 / 1200 |
| Derived helix angular sweep magnitude | 123 degrees | 360 × 410 / 1200 |

The construction helix is analytic: in an axis-aligned frame, its axial coordinate is linear in angular sweep, and its radial coordinates are sine/cosine functions of that angle. Start location, frame orientation and handedness must be recovered before assigning model coordinates. The displayed helix settings alone do not prove that the final loft's leading edge, trailing edge or pitch axis follows this helix exactly.

## Previously recorded native measurements (not remeasured in this pass)

- Shaft diameter 30 mm; base bore diameter 30 mm.
- Rotor 10 solid bodies; base one solid body.
- Assembly axial mate distance 150 mm.
- Three small internal rotor overlaps, approximately 3.3 mm³ each.

## Still required before a fitted parametric baseline can be accepted

- All sketch dimensions, constraints and coordinate transforms.
- Loft profile coordinates, actual section frames and guide-curve use.
- Blade chord, thickness, radial position and pitch versus span.
- Actual blade span and complete rotating envelope, distinct from shaft length and construction helix diameter.
- Hub diameters/heights, support-arm section dimensions and attachment positions.
- Body-copy rotations/translations and circular/linear pattern definitions.
- Base dimensions and assembly component transforms.
- Validated fit residuals on withheld CAD points and regenerated-solid checks.

`tools/extract_helical_baseline.py` is a read-only extractor scaffold for feature dimensions, sketch/edge samples, analytic faces and part hashes. Its full CAD execution is not yet verified: attachment from the restricted execution environment failed. Run with SOLIDWORKS already open from normal PowerShell. Reports must be checked for per-field errors before fitting. It does not yet extract every assembly relationship or every specialized feature definition.

Use the CAD's existing analytic geometry where available. Fit splines to remaining sampled curves with documented residuals. RK4 is not a substitute for fitting a static surface; it would require a specified differential equation and initial conditions.
