# Preregistration: torque-sign and imported-geometry check on the Cheng case

Date: 2026-11-22. Written and pushed before the check runs. User decision: "run it after the queue finishes".

## Question
Is Fluent's negative Cheng Cp (CPU runs −0.108 and −0.166, measured +0.105) caused by a reversed sign? The earlier check `ROTATION_SIGN_CHECK.md` confirmed the generator geometry and the saved axis and ω. It did not check the mesh Fluent actually imported.

## Method (`aero/fluent3d_sign_check.py`)
- **Case and solver:** `solve_cheng_B/cheng_B6_tsr1.46.cas.h5`, GPU solver. Starts only after `queue.done` exists and no Fluent session is running.
- **S1, imported geometry:**
  - Blade wall vertices are taken from Fluent, in a band of ±1 % of the height around mid-height, and grouped into blades by azimuth.
  - For each blade, the section thickness 25 % in from each end is compared. The thicker end is the leading edge.
  - It must lie towards the motion direction v = ω ŷ × r (ω > 0 about +y).
  - The method was tested on synthetic NACA 00xx blades: correct orientation gives true, reversed gives false.
- **S2, still air:**
  - Inlet speed 0, with ω = 63.4 rad/s, the 2° time step and 15 iterations of the TSR 1.46 run.
  - One revolution (180 steps) from hybrid initialisation, using the existing `torque` report (M_y about +y through the origin).
  - A rotor spinning in still air can only be braked, so the second-half mean M_y·ω must be < 0.

## Reading (fixed now)

| S1 | S2 | Conclusion |
| --- | --- | --- |
| all leading edges face motion | power < 0 | **No sign error.** The negative Cheng Cp is a physics or numerics disagreement (transition, settling, mesh, time step), not a sign. |
| all face motion | power > 0 | **Torque sign is flipped** in the report. Cheng and design Cp values change sign. All Fluent results are re-reported. |
| any blade faces backwards | either | **Imported rotor is mirrored or reversed.** Rotation must be reversed and the runs repeated. Flipping the reported sign would **not** fix it. |
| failed or not determined | – | Reported as not determined. No conclusion. |

## Scope
- This checks the sign convention and orientation only. It is not a validation of Fluent's accuracy.
- Visualisation is off for this check.
