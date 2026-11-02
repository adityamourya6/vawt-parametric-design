# Native VAWT assembly inspection — 2026-10-31

Inspected in SOLIDWORKS Premium 2024 SP1.0 through the assembly feature tree and Interference Detection. Source files in Downloads were not saved or geometrically edited.

## Confirmed observations

- Assembly: `Assem vawt.SLDASM`, with components `vawt<1>` and `vawt base<1>`.
- Rotor component is fixed, indicated by `(f)`; base is under-defined, indicated by `(-)`.
- Assembly Mates folder contains only `Concentric1 (vawt<1>,vawt base<1>)`.
- Rotor has 10 solid bodies and native features: Boss-Extrude1, Helix/Spiral1, Loft2, Boss-Extrude2, LPattern1, Boss-Extrude3, Body-Move/Copy1, Body-Move/Copy2, CirPattern1, Boss-Extrude4, plus reference geometry and sketches. Sketch10 is marked under-defined.
- Base has one solid body and native features Boss-Extrude1, Boss-Extrude2, Cut-Extrude1.
- Material is not specified at part level for either part. Body-specific density overrides were not inspected.
- Assembly interference check, coincidence excluded and internal multibody interferences excluded: No Interferences.
- Repeating with internal multibody interferences included: three results, each displayed as approximately 3.3 mm³. The first result explicitly lists the rotor component on both sides. The exact feature/body pairs and intended connection details have not been established.

## Recommended preparation

1. Fix the base and float the rotor for the intended stationary-base mechanism.
2. Preserve shaft-axis alignment and add an axial positioning mate; ensure shaft-axis rotation remains free and check whether concentric rotation is locked.
3. Inspect the three internal overlap results before Boolean union or CFD export. They may represent intended joints, but this is not yet confirmed.
4. Treat the rotor part as a rigid group for mechanical motion. For CFD, prepare a suitable watertight union or solver-compatible multibody representation.
5. Assign appropriate materials or measured mass/inertia before free-rotation/startup simulation.
6. Verify full-revolution clearance and numerical clearance at the base bore. The current static interference check does not establish either.

No full motion, structural, aerodynamic, mesh-convergence, or startup analysis was performed. Generator loading and damping settings were not inspected.
