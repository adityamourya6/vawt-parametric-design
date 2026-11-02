# VAWT assembly preparation and verification

Prepared in SOLIDWORKS Premium 2024 SP1.0 on 2026-10-31.

## Files

Open `Assem vawt_verified.SLDASM`. Its two referenced parts were copied using Pack and Go, with the `_verified` suffix, into this directory. Keep all three CAD files together. Downloads originals were not saved or edited; their sizes and modification timestamps were unchanged at the end of the work.

## Completed changes

- Changed `vawt base_verified<1>` from floating to fixed.
- Changed `vawt_verified<1>` from fixed to floating.
- Retained `Concentric1` between the shaft and base bore. Its context menu offers **Lock Rotation**, confirming that rotation is currently unlocked.
- Added `Distance2`, 150.00 mm between the rotor's Top Plane and the top annular face of the base boss. The existing normal separation was measured as 150 mm before mating; this preserves the supplied axial placement and prevents axial sliding.
- Rebuilt with Ctrl+Q, saved, closed, and reopened the working assembly. Fixed/floating component states and both mates were checked after reopening.
- Rotor azimuth was changed during interactive checks. Part geometry was not changed.

## Geometry checks

| Check | Observation |
|---|---|
| Rotor bodies | 10 solid bodies within one part/component |
| Base bodies | One solid body |
| Shaft outer cylindrical face | Diameter 30.00 mm |
| Base bore cylindrical face | Diameter 30.00 mm |
| Nominal radial clearance | 0.00 mm |
| Internal interferences | Three results, displayed as approximately 3.3 mm³ each |
| Interference component pairs | All three list the rotor part on both sides; none involve the base |

The overlap highlights appear at the lower support-arm/blade connection regions. They were retained because all these bodies are intended to rotate rigidly together. This is not a structural validation of those joints. A later CFD geometry-preparation step should remove internal overlapping fluid boundaries, with suitable union/repair and validation rather than simply exporting overlapping solids.

## Motion checks and limits

Interactive **Rotate Component > About Entity** checks used the rotor's native `Axis1`. The rotor turned while the base remained fixed and its axial placement remained constrained. Additional movements were made with **Collision Detection**, **All components**, and **Stop at collision** enabled, with complex surfaces not ignored. Tested movements proceeded without a collision stop or collision warning.

These were interactive geometry/kinematic checks, not a recorded, angle-resolved 360-degree motion study or dynamic simulation. They do not certify positive clearance at every angle. The visually axisymmetric base makes angularly varying rotor/base collisions unlikely, but the shaft and bore have coincident nominal cylindrical surfaces and no positive running clearance.

## Outstanding design decisions

- For the simplified simulation, the coincident shaft/bore interface can be represented by an ideal revolute constraint.
- For fabrication, select bearings/bushings and define their seats, axial retention, and fits before setting a numerical clearance. No arbitrary bore enlargement was made.
- Material, measured rotor inertia, generator torque/load, and bearing losses are still required before free-rotation/startup simulation. No material or damping values were invented.
- No aerodynamic simulation, CFD mesh, structural analysis, or generator model was created in this preparation step.
