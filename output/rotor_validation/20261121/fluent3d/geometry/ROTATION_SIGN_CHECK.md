# Rotation-direction check (2026-11-22)

**Question:** is Fluent's negative Cheng Cp (first mesh −0.108; mesh B revolution 2 −0.136; measured +0.105) caused by blades moving trailing edge first?

## Set-up convention (`aero/fluent3d_prepare.py`)
- **Rotation:** frame axis [0, 1, 0], omega = TSR·U/R > 0, converted to a sliding mesh.
- **Torque:** moment about [0, 1, 0] through the origin.
- **Wind:** inlet at x minimum, so the flow runs along +x.
- **Sign:** blade velocity is ω ŷ × r, and power = M_y·ω, which is positive when the fluid drives the rotor.

## Geometry (`le_direction_check.py`, using the same blade functions that wrote the STEP files)
- **Method:** for each blade, at the bottom, middle and top sections, the cosine between the trailing-edge-to-leading-edge direction and the local motion direction for +ω about +y.
- **Results:**

  | Rotor | cos, min / max |
  | --- | --- |
  | Cheng (sharp) | 0.993 / 0.993 |
  | doe1105base | 0.999 / 1.000 |
  | doe1105c02 | 1.000 / 1.000 |
  | doe1105c08 | 0.992 / 0.994 |

- **Reading:** every leading edge faces the direction of motion. The geometry and the stated set-up are consistent, so a reversed rotor is **ruled out at the geometry and script level**.

## Not yet confirmed
- That the saved Fluent case still has the mesh-motion axis +y after the MRF-to-sliding conversion. Reading the case file needs h5py, which is not installed.
  - `aero/fluent3d_gpu_bench.py` now records the rotor's saved mesh-motion state and the torque report definition when it loads this case (queued after Cheng revolution 3).
