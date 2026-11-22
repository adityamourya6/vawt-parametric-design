# Fluent Meshing import of the Cheng sliding-mesh domain (feasibility record)

- **Fluent Meshing 2026 R1 (Student)** runs in server mode and is driven from PyFluent 0.44 (`connect_to_fluent`; launching from Python is blocked by the session sandbox, so Fluent is started separately).
- **Geometry:** `aero/rotor3d_geometry.py cheng <step> domain`.
  - Two solids, not fragmented, so the interface stays non-conformal: rotor = cylinder (R 0.315 m, y −0.10 to 0.64 m) minus the 4 blades; stator = box (x −2.1 to 4.2, y −1.62 to 2.16, z ±2.1 m) minus the cylinder.
  - Gmsh writes STEP in mm, so the geometry is scaled by 1000 before writing (fixed after the first import came in 1000× too small).
- **Import:** watertight workflow, `separate_zone_by = 'face'`. Result: 28 face zones, identified by bounding box:

| Zone ids | Surface | Boundary type |
| --- | --- | --- |
| 21 (x = −2.1 m) | upstream face | velocity-inlet |
| 26 (x = +4.2 m) | downstream face | pressure-outlet |
| 22, 23, 24, 25 | box bottom, sides, top | symmetry |
| 27, 28, 29 | stator side of the cylinder (wall, top, bottom) | interface |
| 13, 14, 15 | rotor side of the cylinder | interface |
| 2–12, 16–20 | the 4 blades (surfaces, end caps, blunt trailing edges) | wall |

- **Querying the CAD-preference allowed values crashed Fluent Meshing** (segmentation violation) once. Setting the value directly works.
