# Native loft reconstruction diagnostic, 4 November 2026

Opened `output/verified_assembly/vawt_verified.SLDPRT` with Open Read-only.
Declined the initial rebuild request. The saved reference opened in sketch-edit
state; the tree shows Helix/Spiral1, Loft2, profile/plane features, and later
extrusion and pattern features. No reference file was saved.

Generated run08 using `python tools/prepare_native_loft.py --run run08` and
invoked the emitted SWB through the running SolidWorks application's RunMacro.
The separate Part1 reached the first profile's two arcs and spline data setup.
The log records completion of Dimension, Order and ControlPointsCount setters;
Periodic, SetControlPoints and SetKnotPoints returned without raising an error
or triggering their rejection guards.

The failing statement is `created = sm.CreateSplinesByEqnParams2(sd)`:
error 438, "Object doesn't support this property or method".
This identifies the failing call; it does not establish whether the cause is
method availability, dispatch/marshalling, or argument shape. The API reference
lists this method on ISketchManager, so further interface inspection is needed.

Python compilation and macro generation passed. No reconstructed loft, valid
solid, saved native part, or neutral export was produced. Surface/volume
comparison and CFD/physical validation were not performed. The accepted
geometry and existing presentation deletions were not changed.
