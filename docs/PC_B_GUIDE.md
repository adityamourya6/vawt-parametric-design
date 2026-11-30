# PC B: how to get the code and run the finalist simulations

Written 2026-11-29. **Read this whole file before doing anything.** It is written for the person on PC B and for any AI assistant helping them.

## Your job
Run the project's own Fluent pipeline, unchanged, in two phases.

1. **Phase 1:** the baseline rotor at TSR 1.25. This checks that your PC reproduces the main PC's result. Then **stop and report**.
2. **Phase 2** (only after the owner confirms phase 1): 5 finalist rotors, each at TSR 1.25 and TSR 1.5.

| Design | Runs on |
|---|---|
| N2_balanced | PC B |
| N3_power | PC B |
| N3_ripple | PC B |
| N4_power | PC B |
| N4_balanced | PC B |
| N2_power, N3_balanced, N4_ripple | PC A. Don't run them. |
| N2_ripple | main PC. Don't run it. |

## Rules
1. **Use only the repository's code**, on branch `experiment/rotor-evaluator-validation`.
   - Don't create new scripts or your own meshing or solver pipeline.
   - Don't edit files under `aero/`, `tools/` or `output/`.
   - Don't change mesh sizes, solver settings, time steps or revolution counts.

   (An earlier attempt on another PC built its own pipeline; its results couldn't be compared and had to be redone.)
2. **Run one Fluent session at a time.**
3. **If a command fails,** stop and report the error text (section 10). Don't work around it. The only allowed recovery is the restart procedure in section 9.
4. **"Flow scheme coupled → simple"** when the GPU solver starts is expected. Don't change it.

## 1. Install (skip anything already installed)
- Ansys Fluent 2026 R1 (Student is fine).
- Python 3.14.
- Git for Windows.
- Gmsh 4.15.2 **Python SDK**: the folder that contains `gmsh.py` and the gmsh DLL.
- The exact Python packages. PyFluent must be **0.44.0**:

  ```powershell
  python -m pip install numpy scipy scikit-learn matplotlib opencv-python ansys-fluent-core==0.44.0
  ```

## 2. Get the code
The repository is public, so no GitHub sign-in is needed.

**A. If you already have a `vawt-parametric-design` folder,** don't delete it. Open PowerShell inside it and run:

```powershell
git checkout experiment/rotor-evaluator-validation; git pull
```

If `git pull` complains about local changes, don't discard them. Send the exact message (section 10).

**B. Otherwise, clone just this branch:**

```powershell
git clone --depth 1 --branch experiment/rotor-evaluator-validation https://github.com/adityamourya6/vawt-parametric-design.git
```

```powershell
cd vawt-parametric-design
```

**Then, either way,** run the command below and check that the top commit is `f943ea7` or newer:

```powershell
git log --oneline -3
```

## 3. Point to Fluent and Gmsh
Set these **in the same PowerShell window** that will run the simulation. Change the Gmsh path to where your SDK actually is:

```powershell
$env:FLUENT_EXE = 'C:\Program Files\ANSYS Inc\ANSYS Student\v261\fluent\ntbin\win64\fluent.exe'; $env:GMSH_DIR = 'C:\path\to\gmsh-4.15.2-Windows64-sdk\lib'
```

## 4. Check the environment

```powershell
python -m aero.fluent3d_finalists check
```

The output must show all of these. **Don't continue until it does.**
- `"ok": true`
- `"pyfluent": "0.44.0"`
- an NVIDIA GPU
- `finalist_list` pointing to `finalists.json`

## 5. Phase 1: baseline only, then STOP and report

```powershell
python -m aero.fluent3d_finalists run --label pcB --reference --no-video
```

**What it does, with no input needed:**
1. Builds the baseline geometry and meshes it in Fluent Meshing:
   - watertight workflow;
   - 6 mm blade faces;
   - 6 boundary layers, first height 1.5 mm;
   - poly-hexcore fill.
2. Prepares the case and runs **TSR 1.25**:
   - 2° time steps, 15 iterations per step;
   - 6–8 revolutions, stopping when the mean Cp of the last 3 revolutions is within 0.01 of the previous 3.
3. Writes `output/rotor_validation/finalists/reference_pcB/reference_check.json`, comparing your result with the main PC's **Cp −0.0081** (tolerance ±0.005).
4. Stops.

**Time:** about 2.5–3.5 h (an estimate from the main PC's GPU runs).

**Then stop and send the owner:**
- `reference_check.json`;
- the run's `status.json` from `output/rotor_validation/finalists/reference_pcB/runs/`;
- the mesh log `output/rotor_validation/finalists/reference_pcB/mesh_doe1105base/mesh_B6.log`;
- the output of the environment check and of `git log --oneline -3`.

**Don't start phase 2 until the owner confirms.**

## 6. Phase 2: the 5 designs (only after the owner confirms phase 1)

```powershell
python -m aero.fluent3d_finalists run --label pcB --designs N2_balanced N3_power N3_ripple N4_power N4_balanced --reference --no-video
```

**What it does:**
1. **Reuses** the finished baseline reference. If that reference was outside the tolerance, it first also runs the baseline at TSR 1.5, so your designs are compared with your own baseline.
2. **Meshes and prepares each design** with the same settings as phase 1. Geometry comes from `output/rotor_validation/finalists/<name>/`.
   - A safety check refuses a broken mesh before it reaches the solver.
   - If a design's CAD can't be meshed, the runner rebuilds it with a ruled loft (amendment A20) and logs `loft_<name>`. That can take about 10 minutes of failed meshing first; this is expected.
3. **Runs TSR 1.25, then TSR 1.5** for each design.
4. **Commits and pushes** `status.json`, `torque.out` and `queue_status.json` after each run. If the push fails, it prints a warning, keeps the commit locally and carries on. That's fine; see section 10.

**Time:** 10 runs at about 2.5–3.5 h each (an estimate), so about 1–1.5 days. Keep the PC plugged in and awake (disable sleep), and don't close the PowerShell window. Finished runs are skipped if you run the command again.

## 7. How to check it's working
- **Mesh:** `output/rotor_validation/finalists/<name>/mesh_<name>/mesh_B6.log` should show `REGION CHECK`, a cell count of about 400,000–550,000 (the baseline gave about 531,000 on the main PC) and a `WROTE` line. About 200,000 cells means the wrong mesh.
- **Progress:** `output/rotor_validation/finalists/<name>/queue_status.json`.
- **Each finished run:** `output/rotor_validation/finalists/<name>/runs/<name>_tsr<TSR>_gpu/status.json` should contain:
  - `"finished": true`;
  - `"settled": true`;
  - a `cp_per_rev` list of 6–8 values.

## 8. Expected reference result
In `reference_check.json`, `cp` should be close to **−0.0081** and `within_tolerance` should be `true`. If it's `false` with the unchanged pipeline, report it. Don't change anything to make it pass.

## 9. If the PC restarts or a run crashes
1. Find the run that didn't finish: its `status.json` doesn't have `"finished": true`.
2. **Delete that run's folder** `output/rotor_validation/finalists/<name>/runs/<name>_tsr<TSR>_gpu` and its `.log` file. Don't try to resume it: a resumed run loses its earlier torque history.
3. Close leftover Fluent processes (`fluent.exe`, `cx2610.exe`) in Task Manager.
4. Run the **same command** again (phase 1 or phase 2, whichever was running).

## 10. What to send back
- **If the push worked:** nothing extra; the results are in git.
- **If not:** zip and send only these:
  - `output/rotor_validation/finalists/reference_pcB/reference_check.json`;
  - every `output/rotor_validation/finalists/*/runs/*/status.json` and `torque.out`;
  - every `output/rotor_validation/finalists/*/queue_status.json`;
  - every `output/rotor_validation/finalists/*/mesh_*/*.log`.

  **Don't** send `.cas.h5`, `.dat.h5`, `.msh.h5`, frames or videos. Keep those on the PC.
- **Also report:**
  - the output of `python -m aero.fluent3d_finalists check`;
  - the output of `git log --oneline -3`;
  - any error messages exactly as printed;
  - any step you had to repeat.
