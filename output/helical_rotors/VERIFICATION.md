# Blades-only native rotor validation

Source: `output/native_loft_reconstruction/twist06combined`, using the accepted
nonlinear combined candidate (R=125 mm, Phi=120 degrees, a=0.1, scale=1.02,
thickness multiplier=1.02). Original CAD and the accepted main baseline are unchanged.

| Run | Blades | Spacing | Minimum pair distance (mm) | Native intersecting pairs |
| --- | ---: | ---: | ---: | ---: |
| count2final | 2 | 180 degrees | 210.851901 | 0 of 1 |
| count3final | 3 | 120 degrees | 126.351301 | 0 of 3 |
| count4final | 4 | 90 degrees | 75.940117 | 0 of 6 |

Each run contains `rotor.SLDPRT`, `rotor.igs` and `validation.json` with input
parameters, source/output fingerprints, per-blade and per-pair evidence.
All native rebuilds pass, with the requested number of separate solid bodies
and zero native body faults. Each copy is checked against 100 corresponding
underlying-surface points transformed from the source; these samples include
untrimmed surface areas and are a representation check, not a global Hausdorff
distance certification. Equal angular spacing is prescribed by the rigid
transforms and verified through these native coordinates.

The source conservative radius upper bound is invariant under rotations about
global Y. Including an additional 1e-6 mm transform guard gives an upper bound
137.160436854 mm and clearance 0.807054618 mm against fixed R_max
137.967491472 mm. This uses the source NURBS enclosure, not coarse rotor samples.

Pair distances use native IModelDoc2.ClosestDistance on solid bodies; temporary
copies independently undergo IBody2.Operations2 intersection. All ten operations
return no intersection bodies and error code zero. See the official
[distance API](https://help.solidworks.com/2022/english/api/sldworksapi/solidworks.interop.sldworks~solidworks.interop.sldworks.imodeldoc2~closestdistance.html)
and [Boolean API](https://help.solidworks.com/2011/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IBody2~Operations2.html).

Thirty automated helical tests pass, including shaft-axis rotation invariants
and allowed-count derivation. The source nonlinear guide and loft precision
limitations remain applicable. These static imported body copies require
regeneration after changing source shape. No supports, shaft, joints, tolerances,
CFD, physical performance or full approved parameter-domain validation is claimed.
