# Running the Fluent finalists on another PC

The **7 finalists** (power, balanced and ripple per blade count; for 2 and 3 blades the balanced and ripple searches chose the same design) are split across three PCs: **3 on the main PC and 2 on each of the other two.** Each PC runs its designs blades-only at TSR 1.25 and 1.5, with the same set-up as the baseline (plan amendments A15, A16). The finalist list is in `output/rotor_validation/finalists/finalists.json`. Assignment: **main** N2_power, N3_balanced_ripple, N4_ripple; **pc2** N2_balanced_ripple, N4_power; **pc3** N3_power, N4_balanced.

## 1. One-time set-up
1. **Install** Ansys Fluent 2026 R1 Student (or the same version as the main PC). It needs an NVIDIA GPU for the GPU solver.
2. **Install** Python 3.14 and the packages: `numpy scipy scikit-learn matplotlib ansys-fluent-core==0.44.0 opencv-python`. Install Gmsh 4.15.2 (the Python SDK folder).
3. **Get the code:**

   ```powershell
   git clone https://github.com/adityamourya6/vawt-parametric-design.git
   ```

   ```powershell
   cd vawt-parametric-design; git checkout experiment/rotor-evaluator-validation
   ```

4. **If Fluent or Gmsh is not in the default folder,** point to them:

   ```powershell
   $env:FLUENT_EXE = 'C:\Program Files\ANSYS Inc\ANSYS Student\v261\fluent\ntbin\win64\fluent.exe'; $env:GMSH_DIR = 'C:\path\to\gmsh-4.15.2'
   ```

5. **Check:** all entries must be found, and `ok` must be `true`.

   ```powershell
   python -m aero.fluent3d_finalists check
   ```

## 2. Run (after the finalist list is pushed)
```powershell
git pull
```

Use the PC label and the design names you were given, for example:

```powershell
python -m aero.fluent3d_finalists run --label pc2 --designs N2_balanced_ripple N4_power --reference
```

- `--reference` first reruns the baseline at TSR 1.25, about 2 h. It must agree with the main PC's −0.0081 within **0.005**. If it does not, that PC's finalists are judged against **its own** baseline (A16), so both baseline TSRs are then run on it.
- Each design takes two runs. Full-simulation videos make each run about 5–7 h (estimate), so allow about 1–1.5 days per PC for 2 designs (plus about 2 h for the reference run).
- After each run, the small result files are committed and pushed automatically.
- **Keep the PC awake.** Only one Fluent session can run at a time.

## 3. What stays on the PC
- **Videos:** each run's folder holds `wind_top_movie.mp4`, `wind_side_movie.mp4`, `wind_iso_movie.mp4`, `pressure_movie.mp4` and `vortex_movie.mp4`. Each covers the whole simulation, all revolutions, at a frame every 10° (about 50–60 s per video).
- **Also kept locally:** frames, pictures and the large `latest.cas.h5` / `latest.dat.h5` files.
- These are too large for git. Copy the `output/rotor_validation/finalists/<design>/runs/` folders to the main PC (USB drive or shared folder) when the runs finish.
