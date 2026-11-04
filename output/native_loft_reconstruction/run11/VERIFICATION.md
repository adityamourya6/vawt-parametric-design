# Native profile reconstruction

Created a fresh SolidWorks part through `tools/run_native_loft.py --build-profiles run11`.
The original reference was not edited or saved. Each of the three new sketches
contains two circular arcs and one cubic B-spline from the recovered inputs.

The native COM call to CreateSplinesByEqnParams2 succeeds with explicit method
dispatch and a SplineParamData object. The previous SWB path failed at this call.
The installed type library also confirms that ISketch does not expose GetFeature;
the runner names the completed sketch using FeatureByPositionReverse instead.

Compared 101 native spline curve evaluations per profile with independently
evaluated recovered B-splines in sketch coordinates. Maximum sampled difference
was 6.21e-14 mm. All three datum-plane residuals were zero. Each sketch contains
three segments. Native part save reported zero errors and warnings; the tree
and curves were visually inspected. Python compilation and whitespace checks pass.

These checks validate the joining splines at sampled parameters and basic sketch
construction. They do not yet verify every arc, profile closure, a loft, a solid,
the complete blade surface, CFD, or physical performance.

API reference: https://help.solidworks.com/2022/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISketchManager~CreateSplinesByEqnParams2.html
