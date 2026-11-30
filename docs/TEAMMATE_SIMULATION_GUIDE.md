# Fluent simulation guide for the 9 finalist rotors

This is the complete set-up for simulating the optimised rotors in Ansys Fluent. It matches exactly the set-up that produced the baseline results, so your numbers can be compared directly with ours. Please follow it as written. If you have to change anything, write down what and why.

## 1. Who runs what

There are **9 finalist designs**: for each blade count (2, 3, 4), the best design of the **power**, **balanced** and **ripple** searches. For 2 and 3 blades, the balanced and ripple searches both picked the same design, so the ripple slot takes that search's next-best design (plan amendment A19).

| PC | Designs | Runs |
| --- | --- | --- |
| **PC A** | N2_power, N2_ripple, N3_balanced, N4_ripple | 4 designs × 2 TSRs = 8 runs, plus 1 baseline reference run |
| **PC B** | N2_balanced, N3_power, N3_ripple, N4_power, N4_balanced | 5 designs × 2 TSRs = 10 runs, plus 1 baseline reference run |

- **Each design is run at two tip-speed ratios: 1.25 and 1.5.**
- Each PC **first** reruns the baseline at TSR 1.25 to check that your PC matches ours (section 6).
- Time per run is about 3–7 h, depending on the GPU and whether videos are recorded (estimate). Plan on **about 2–3 days for PC A and 3–3.5 days for PC B**.

## 2. What you need

- Ansys **Fluent 2026 R1** (Student is fine; its cell limit is about 1 million cells, which is what the mesh below is designed for).
- An **NVIDIA GPU**. We use Fluent's native GPU solver.
- For the automated route only:
  - Python 3.14 with `numpy scipy scikit-learn matplotlib ansys-fluent-core==0.44.0 opencv-python`;
  - Gmsh 4.15.2 (the Python SDK folder).

## 3. Files to use

All paths are inside the repository (`git clone https://github.com/adityamourya6/vawt-parametric-design.git`, then `git checkout experiment/rotor-evaluator-validation`).

### For the CFD (upload or import these)

| Design | **CFD geometry: import this into Fluent Meshing** |
| --- | --- |
| N2_power | `output/rotor_validation/finalists/N2_power/geometry/N2_power_domain_sharp.step` |
| N2_balanced | `output/rotor_validation/finalists/N2_balanced/geometry/N2_balanced_domain_sharp.step` |
| N2_ripple | `output/rotor_validation/finalists/N2_ripple/geometry/N2_ripple_domain_sharp.step` |
| N3_power | `output/rotor_validation/finalists/N3_power/geometry/N3_power_domain_sharp.step` |
| N3_balanced | `output/rotor_validation/finalists/N3_balanced/geometry/N3_balanced_domain_sharp.step` |
| N3_ripple | `output/rotor_validation/finalists/N3_ripple/geometry/N3_ripple_domain_sharp.step` |
| N4_power | `output/rotor_validation/finalists/N4_power/geometry/N4_power_domain_sharp.step` |
| N4_balanced | `output/rotor_validation/finalists/N4_balanced/geometry/N4_balanced_domain_sharp.step` |
| N4_ripple | `output/rotor_validation/finalists/N4_ripple/geometry/N4_ripple_domain_sharp.step` |
| Baseline (reference run) | `output/rotor_validation/finalists/baseline_reference/doe1105base_domain_sharp.step` |

- Each domain STEP already contains the **two air volumes** for a sliding-mesh run:
  - a **rotor cylinder** with the blades cut out;
  - the **stator box** around it.
  
  You don't build the flow domain yourself.
- **Units: millimetres.**
- **Flow is along +x. The rotation axis is +y, through the origin.**
- The blade shape is lofted through 17 sections. The sections are in `output/rotor_validation/finalists/sections/<name>.json`, and the size of each domain is in `.../geometry/<name>_domain_sharp.json`.

### For viewing only (do NOT use these for the CFD)

- `output/cad_exports/20261125/<name>/<name>_blade.step`: one blade.
- `output/cad_exports/20261125/<name>/<name>_rotor.step`: all blades.
- `output/cad_exports/20261125/<name>/<name>_full.step`: blades, support arms, shaft and hubs, and base.

These open in SolidWorks. **The finalists are simulated blades only, with no arms, shaft or base** (plan amendment A15), the same as the baseline.

## 4. Route 1 (recommended): automated script

This runs exactly our pipeline: domain, mesh, case set-up, solve, settle check, pictures and videos. It also pushes the small result files to git after each run.

1. **Check the environment:**

   ```powershell
   python -m aero.fluent3d_finalists check
   ```

   It must print `"ok": true`. If Fluent or Gmsh is in another folder, set:

   ```powershell
   $env:FLUENT_EXE = 'C:\Program Files\ANSYS Inc\ANSYS Student\v261\fluent\ntbin\win64\fluent.exe'; $env:GMSH_DIR = 'C:\path\to\gmsh-4.15.2'
   ```

2. **Run.**

   PC A:

   ```powershell
   python -m aero.fluent3d_finalists run --label pcA --designs N2_power N2_ripple N3_balanced N4_ripple --reference
   ```

   PC B:

   ```powershell
   python -m aero.fluent3d_finalists run --label pcB --designs N2_balanced N3_power N3_ripple N4_power N4_balanced --reference
   ```

3. **Keep the PC awake and plugged in.** Only one Fluent session can run at a time.
4. **If the PC restarts,** first delete the folder of the run that was cut off: `output/rotor_validation/finalists/<name>/runs/<name>_tsr<TSR>_gpu` and its `.log`. Then run the same command again. Finished runs are skipped. Don't let a cut-off run resume: in our tests a resumed run lost its earlier torque history.

## 5. Route 2: manual set-up in Fluent

Use these settings if you set up Fluent by hand. Every value matches the automated route.

### 5.1 Meshing (Fluent Meshing, watertight geometry workflow)
- **Import:** the design's `<name>_domain_sharp.step`, length unit **mm**, separate zones **by face**.
- **Name and type the boundaries:**

  | Face | Position | Type |
  | --- | --- | --- |
  | Inlet | the plane at x = −10R | velocity-inlet |
  | Outlet | the plane at x = +20R | pressure-outlet |
  | The other 4 box faces | | symmetry |
  | Rotor cylinder faces | side and both caps | **interface** |
  | Blade surfaces | | wall |

- **Local face sizes:**
  - blades: **6 mm** (if the mesh goes over the cell limit, use 7 mm, then 8 mm);
  - interface cylinder: **30 mm**.
- **Global surface mesh:** minimum size **1.5 mm**, maximum size **1600 mm**, growth rate **1.3**.
- **Boundary layers on the blades:** **6 layers**, offset method **uniform**, **first height 1.5 mm**, growth rate **1.2**.
- **Regions:** the blade interiors are closed volumes. Make them **dead** (not meshed).
- **Volume fill:** **poly-hexcore**.
- **Cell count:** must be **under about 1,000,000** (Student limit).

### 5.2 Solver set-up (3D, double precision, GPU solver)
- **General:** pressure-based, **transient, second-order implicit in time**.
- **Viscous model:** **k-ω SST**, standard wall treatment.
- **Material:** air, default properties. **ρ = 1.225 kg/m³** is used in the Cp formula.
- **Cell zones:**
  - delete any blade-interior fluid zones;
  - the **rotor cylinder** zone gets mesh motion (sliding mesh), rotating about **axis (0, 1, 0) through (0, 0, 0)** at ω from the table in 5.4;
  - the stator box is stationary.
- **Interfaces:** pair each rotor and stator interface face as a mesh interface. If Fluent shows them as wall pairs, change them to interior or interface.
- **Boundary conditions:**
  - velocity inlet **6.0 m/s** along +x, **turbulence intensity 1%** (default viscosity ratio);
  - pressure outlet at gauge 0 Pa;
  - symmetry on the 4 side faces.
- **Solution methods:** **Coupled** pressure–velocity is set in the case. The GPU solver switches it to SIMPLE automatically for transient runs; the main PC's runs did the same, so leave it.
- **Report definition:**
  - a **moment** report on **all blade walls**, about axis **(0, 1, 0)** through **(0, 0, 0)**;
  - write it to a report file every time step.

  This is the torque.
- **Initialisation:** hybrid.
- **Run calculation:**
  - **time step = 2° of rotation**, i.e. Δt = (2π/180)/ω (table in 5.4), so **180 steps per revolution**;
  - **15 iterations per time step**, with residual convergence checks **switched off**, so every step uses all 15.

### 5.3 How long to run, and what to calculate
- **Revolutions:** at least **6**, at most **8**.
- After each revolution, compute that revolution's mean power coefficient:

  **Cp = (mean torque × ω) / (0.5 × 1.225 × A × 6.0³)**, where **A = 2R × H**. R and H for each design are in the table below.
- **Settled:** stop when the mean Cp of the **last 3** revolutions differs from the mean of the **previous 3** by **≤ 0.01**, checked from revolution 6. If it isn't settled by revolution 8, stop and report "not settled".
- **Reported Cp** = mean of the last 3 revolutions.
- **Torque ripple** for each revolution: **ΔCq = (Q_max − Q_min) / (0.5 × 1.225 × 6.0² × A × R)**. Report the mean over the last 3 revolutions.

### 5.4 Numbers for each design (R = reference radius, H = 0.410 m)

| Design | Blades | R (m) | A = 2RH (m²) | TSR | ω (rad/s) | rpm | Δt for 2° (s) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| N2_power | 2 | 0.1379 | 0.1131 | 1.25 | 54.371 | 519.2 | 6.4200e-04 |
|  |  |  |  | 1.5 | 65.246 | 623.0 | 5.3500e-04 |
| N2_balanced | 2 | 0.1374 | 0.1127 | 1.25 | 54.584 | 521.2 | 6.3951e-04 |
|  |  |  |  | 1.5 | 65.500 | 625.5 | 5.3292e-04 |
| N2_ripple | 2 | 0.1372 | 0.1125 | 1.25 | 54.655 | 521.9 | 6.3867e-04 |
|  |  |  |  | 1.5 | 65.586 | 626.3 | 5.3223e-04 |
| N3_power | 3 | 0.1377 | 0.1129 | 1.25 | 54.455 | 520.0 | 6.4101e-04 |
|  |  |  |  | 1.5 | 65.346 | 624.0 | 5.3418e-04 |
| N3_balanced | 3 | 0.1379 | 0.1131 | 1.25 | 54.369 | 519.2 | 6.4203e-04 |
|  |  |  |  | 1.5 | 65.243 | 623.0 | 5.3502e-04 |
| N3_ripple | 3 | 0.1370 | 0.1123 | 1.25 | 54.759 | 522.9 | 6.3746e-04 |
|  |  |  |  | 1.5 | 65.710 | 627.5 | 5.3122e-04 |
| N4_power | 4 | 0.1378 | 0.1130 | 1.25 | 54.410 | 519.6 | 6.4154e-04 |
|  |  |  |  | 1.5 | 65.292 | 623.5 | 5.3462e-04 |
| N4_balanced | 4 | 0.1378 | 0.1130 | 1.25 | 54.412 | 519.6 | 6.4152e-04 |
|  |  |  |  | 1.5 | 65.295 | 623.5 | 5.3460e-04 |
| N4_ripple | 4 | 0.1363 | 0.1117 | 1.25 | 55.042 | 525.6 | 6.3418e-04 |
|  |  |  |  | 1.5 | 66.050 | 630.7 | 5.2848e-04 |
| Baseline (reference) | 3 | 0.1340 | 0.1099 | 1.25 | 55.970 | 534.5 | 6.2366e-04 |

- R is each design's outermost blade radius, taken from its sections. It sets both the TSR and the area.
- The domain box scales with R (x from −10R to +20R, y from −3H to +4H, z from −10R to +10R). The STEP files already have the right sizes.

## 6. The reference check (do this first on each PC)
- Run the **baseline** (`doe1105base_domain_sharp.step`) at **TSR 1.25** with the settings above.
- Our result: **Cp = −0.0081** (mean of the last 3 revolutions).
- Your result must agree **within ±0.005**.
- If it doesn't agree, your PC's finalists are compared with **your own** baseline (plan amendment A16), so then run the baseline at TSR 1.5 too.

## 7. What to send back

For each run (design × TSR):
- `status.json` and `torque.out` (one torque value per time step); also `torque_zones.out` if you have it.
- The mesh cell count, and the blade face size actually used (6, 7 or 8 mm).
- Whether it settled, and after how many revolutions.
- Any warnings or changes from this guide.
- The automated route pushes these files to git itself. Videos, frames and the large `.cas.h5`/`.dat.h5` files stay on your PC: copy the `runs/` folders to a USB drive or a shared folder.

## 8. How the results are read (scope)
- **This is 3D CFD and has not been validated against measurements.** On a measured helical rotor (Cheng et al. 2017), this Fluent set-up read **0.22 too low** in Cp, and that is still being investigated.
- So the numbers are used to **compare each finalist with the baseline under identical settings**, not as absolute power predictions.
- The QBlade screen values for each finalist are in `output/rotor_validation/finalists/finalists.json` for comparison.
