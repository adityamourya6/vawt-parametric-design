# Fluent strut pilot: baseline with support arms and shaft (amendment A12)

- **Written:** 2026-11-23, before this run.
- **User decision:** "yes set up the strut pilot to run next", after "why not simulate with struts itself in ansys for finalists as we are either way optimising using qblade with struts".
- **Code:** `aero/fluent3d_strut_pilot.py`. It starts only after the 3-design queue (A7) has finished, because the licence allows one Fluent session.

## Questions it answers
1. Does the full rotor (blades + 6 arms + shaft/hubs) mesh under the Student cell cap, with the same pipeline (6 mm, then 7 and 8 mm)?
2. What is the strut loss in our Fluent set-up at TSR 1.25?
   - Measured as the blades-only baseline Cp (−0.0081, `20261121/fluent3d/runs/doe1105base_tsr1.25_gpu`) minus the with-struts Cp.
3. How does that compare with QBlade's arm loss on the same rotor and point: 0.0039 with NACA 0021 tables, 0.0093 with Cd(0) = 0.08 (`screening/strut_sensitivity/results.json`)?

## Geometry (`output/cad_exports/20261123/baseline/baseline_full.step`, `tools/build_full_cad.py`)
- Blades: direct-G1 law.
- Arms: built from the section-7 equations. Their volume matches the verified SolidWorks arms to 0.015%.
- Shaft and hubs: the verified supported-baseline body.
- **Stated deviations:**
  - The base is left out: it lies entirely below the rotating zone.
  - The shaft is cut 5 mm above the rotating-zone floor (y = −97.9 mm), so no wall crosses the sliding interface. Its lower part is left out.
  - The shaft bore (15 mm) stays as a small open air channel, as in the CAD body.
- **Domain:** identical to the blades-only runs (rotor cylinder radius 1.5 R, y from −chord to H + chord, same stator box). Built: 2 fluid volumes, rotor air 0.07645 m³ (`geometry/domain.json`).

## Solver and reading (fixed now)
- **Set-up:** same as amendment E, GPU, TSR 1.25, U = 6 m/s, same settle rule and cap. The torque report sums every rotor wall (blades, arms and shaft).
- **Result labels:** the Fluent strut loss is reported as measured in our unvalidated CFD.
- **QBlade strut model check:**
  - "consistent" if the Fluent loss lies within 0.0039–0.0093, or within the hand estimate's chord-corrected range;
  - otherwise the QBlade strut drag setting (A8) is revisited before the 3-PC run.
- **What happens next:**
  - **If the mesh fails at all three sizes, or the run does not finish:** the finalists stay blades-only in Fluent with a strut correction, as before.
  - **If it works:** the A9 finalists and the baseline run with struts in Fluent. The blades-only QBlade reruns (A8) are then not needed for those designs.
- **Cost:** about 2–4 h including meshing (estimate).
