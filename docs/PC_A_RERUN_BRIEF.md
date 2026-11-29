# PC A rerun: instructions for the AI assistant running the simulations

**Read this whole file before doing anything.** The task is to run the project's own Fluent pipeline unchanged on 4 finalist rotors and the baseline. The previous attempt built its own pipeline (Gmsh surface triangulation, different meshes, PyFluent 0.42.1). Its results could not be compared with the main PC's. **This time, do not write, generate or modify any simulation code.** Run the commands below exactly as written.

## Rules
1. **Use only the repository's code**, on branch `experiment/rotor-evaluator-validation`. Do not create new scripts, and do not edit files under `aero/`, `tools/` or `output/`. Do not change mesh sizes, solver settings, time steps or revolution counts.
2. **Run one Fluent session at a time.** Don't start parallel runs or extra "GPU" folders.
3. **If a command fails,** stop and report the error text (section 7). Don't work around it by changing settings or writing replacement code. The only allowed recovery is the restart procedure in section 6.
4. **Fluent may report "flow scheme coupled → simple"** when the GPU solver starts. That is expected; the main PC's runs did the same. Don't change it.

## 1. One-time set-up (PowerShell)
1. **Install:**
   - Ansys Fluent 2026 R1 (Student is fine);
   - Python 3.14;
   - Gmsh 4.15.2 Python SDK (the folder containing `gmsh.py` and the gmsh DLL).
2. **Install the exact Python packages.** PyFluent must be **0.44.0**, not 0.42:

   ```powershell
   python -m pip install numpy scipy scikit-learn matplotlib opencv-python ansys-fluent-core==0.44.0
   ```

3. **Get the code** into a fresh folder:

   ```powershell
   git clone https://github.com/adityamourya6/vawt-parametric-design.git
   ```

   ```powershell
   cd vawt-parametric-design; git checkout experiment/rotor-evaluator-validation; git pull
   ```

4. **Point to Fluent and Gmsh** if they're not in the default folders. Set these in the same PowerShell window that runs the simulation:

   ```powershell
   $env:FLUENT_EXE = 'C:\Program Files\ANSYS Inc\ANSYS Student\v261\fluent\ntbin\win64\fluent.exe'; $env:GMSH_DIR = 'C:\path\to\gmsh-4.15.2-Windows64-sdk\lib'
   ```

5. **Check the environment:**

   ```powershell
   python -m aero.fluent3d_finalists check
   ```

   The output must show `"ok": true`, `"pyfluent": "0.44.0"`, an NVIDIA GPU, and `finalist_list` pointing to `finalists.json`. **Don't continue until it does.**

## 2. Phase 1: baseline only, then STOP and report

Run this **first and alone**, from the repository folder:

```powershell
python -m aero.fluent3d_finalists run --label pcA --reference --no-video
```

**What it does, with no input needed:**
- Builds the baseline geometry and meshes it in Fluent Meshing:
  - watertight workflow;
  - 6 mm blade faces;
  - 6 boundary layers, first height 1.5 mm;
  - poly-hexcore fill.
- Prepares the case and runs **TSR 1.25**:
  - 2° time steps, 15 iterations per step;
  - 6–8 revolutions, stopping when the mean Cp of the last 3 revolutions is within 0.01 of the previous 3.
- Writes `output/rotor_validation/finalists/reference_pcA/reference_check.json`, comparing the result with the main PC's **Cp −0.0081** (tolerance ±0.005).
- Then it stops. **Time:** about 2–4 h (estimate).

**Then stop and send the phase 1 report** (section 7) to the project owner, including:
- `reference_check.json`;
- the run's `status.json`;
- the mesh log `output/rotor_validation/finalists/reference_pcA/mesh_doe1105base/mesh_B6.log` (or whichever `mesh_B*.log` exists);
- the output of the environment check.

**Don't start phase 2 until the owner confirms.**

## 3. Phase 2: the 4 designs (only after the owner confirms phase 1)

```powershell
python -m aero.fluent3d_finalists run --label pcA --designs N2_power N2_ripple N3_balanced N4_ripple --reference
```

- The finished baseline reference is reused, not rerun. If its check was outside the tolerance, this command first runs the baseline at TSR 1.5 as well, so this PC's designs are compared with this PC's own baseline.
- Then each design, with geometry from `output/rotor_validation/finalists/<name>/`, is meshed, prepared and run at **TSR 1.25 and 1.5**, with the same settings as phase 1, followed by pictures and full-run videos.
- After each run, it commits `status.json`, `torque.out` and `queue_status.json` and tries to push. **If you don't have push access, that's fine:** it prints a warning, keeps the commit local, and carries on.
- **Time:** 8–9 runs at about 5–8 h each with videos (estimate), so about 2–3 days. Adding `--no-video` saves about 3–4 h per run, and the Cp and ripple results are unaffected.

**Keep the PC awake and plugged in** (disable sleep), and don't close the PowerShell window.

## 4. How to check it's working
- **Mesh log:** `output/rotor_validation/finalists/<name>/mesh_<name>/mesh_B6.log` should show the cell count. The baseline gave **about 531,000 cells** on the main PC; a run with only about 200,000 cells means the wrong mesh.
- **Progress:** `output/rotor_validation/finalists/<name>/queue_status.json`.
- **Each finished run:** `output/rotor_validation/finalists/<name>/runs/<name>_tsr<TSR>_gpu/status.json` should contain `"finished": true` and `"settled": true`, and a `cp_per_rev` list of 6–8 values.

## 5. Expected reference result
`output/rotor_validation/finalists/reference_pcA/reference_check.json`: `cp` should be close to **−0.0081**, and `within_tolerance` should be `true`. If it's `false` with the same pipeline, report it. Don't change anything to make it pass.

## 6. If the PC restarts or a run crashes
1. Find the run that didn't finish: its `status.json` doesn't have `"finished": true`.
2. **Delete that run's folder** `output/rotor_validation/finalists/<name>/runs/<name>_tsr<TSR>_gpu` **and** its `.log` file. Don't try to resume it: a resumed run loses its earlier torque history.
3. Close any leftover Fluent processes (`fluent.exe`, `cx2610.exe`) in Task Manager.
4. Run the **same command** again (phase 1 or phase 2, whichever was running). Finished runs and meshes are skipped automatically.

## 6b. If Fluent reports "bad object header version number"
This means the mesh file was cut off while it was being written (the runner used to force-close Fluent as soon as the meshing script returned). Fixed on 2026-11-29: the meshing script now waits until the file stops growing and closes Fluent itself, and the runner checks every `.msh.h5` (HDF5 signature plus the end-of-file address in its header against the real size) before using it. A damaged mesh is renamed to `*.msh.h5.bad<time>` and made again automatically.
1. `git pull` (you need commit "Stop cutting off mesh files" or later).
2. Close any leftover Fluent processes in Task Manager.
3. Delete `output/rotor_validation/finalists/<name>/solve_<name>/` if it exists but has no `<name>.cas.h5`.
4. Run the **same command** again. You don't need to delete the damaged mesh: it is set aside automatically.
5. If it happens again, send `mesh_<name>/mesh_B7.log`, `solve_<name>/prepare.log`, the size of the `.msh.h5` file in bytes, and the free disk space.

## 7. What to send back
- **If push worked:** nothing extra; the results are in git.
- **If not:** zip and send only these:
  - `output/rotor_validation/finalists/reference_pcA/reference_check.json`;
  - every `output/rotor_validation/finalists/*/runs/*/status.json` and `torque.out`;
  - every `output/rotor_validation/finalists/*/queue_status.json`;
  - every `output/rotor_validation/finalists/*/mesh_*/*.log`.

  **Don't** send `.cas.h5`, `.dat.h5`, `.msh.h5`, frames or videos. Keep those on the PC.
- **Also report:** the output of `python -m aero.fluent3d_finalists check`, the cell count of each mesh, any error messages exactly as printed, and any step you had to repeat.
