# PC A: how to get the code and run the finalist simulations

Updated 2026-11-29. **Read this whole file before doing anything.** It is written for the person on PC A and for any AI assistant helping them.

## Your job
Run the project's own Fluent pipeline, unchanged, on **3 finalist rotors**:

| Design | Status |
|---|---|
| N2_power | PC A |
| N3_balanced | PC A |
| N4_ripple | PC A |
| N2_ripple | **moved to the main PC on 2026-11-29. Don't run it.** |

Each design runs at **TSR 1.25 and TSR 1.5**. The baseline reference you already ran is reused and is not rerun.

## Rules
1. **Use only the repository's code**, on branch `experiment/rotor-evaluator-validation`.
   - Don't create new scripts.
   - Don't edit files under `aero/`, `tools/` or `output/`.
   - Don't change mesh sizes, solver settings, time steps or revolution counts.
2. **Run one Fluent session at a time.**
3. **If a command fails,** stop and report the error text (section 8). Don't work around it. The only allowed recovery is the restart procedure in section 7.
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

### A. You already have the repository folder (PC A does): update it in place
**Don't delete it and don't clone it again.** Your finished runs exist only in that folder; they never reached GitHub. Open PowerShell **inside your existing `vawt-parametric-design` folder** and run:

```powershell
git checkout experiment/rotor-evaluator-validation; git pull
```

- If `git pull` complains about local changes, **don't discard them.** Send the exact message (section 8).
- Then run this and check that the top commit is `507fabf` or newer:

  ```powershell
  git log --oneline -3
  ```

### B. A new PC, or you really have no copy: fresh clone
The repository is public, so no GitHub sign-in is needed to download it. This gets only the branch you need, without history:

```powershell
git clone --depth 1 --branch experiment/rotor-evaluator-validation https://github.com/adityamourya6/vawt-parametric-design.git
```

```powershell
cd vawt-parametric-design
```

If you had finished runs in an older folder, copy these folders from the old copy into the new one before running anything:
- `output/rotor_validation/finalists/reference_pcA/`
- `output/rotor_validation/finalists/<design>/` for each design you finished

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

## 5. Clean up the failed N2_ripple attempt
Close all Fluent processes (`fluent.exe`, `cx2610.exe`) in Task Manager. Then delete the N2_ripple folder on PC A so it can't be picked up by mistake:

```powershell
Remove-Item -Recurse -Force output\rotor_validation\finalists\N2_ripple\mesh_N2_ripple, output\rotor_validation\finalists\N2_ripple\solve_N2_ripple -ErrorAction SilentlyContinue
```

## 6. Run the 3 designs
Run from the repository folder:

```powershell
python -m aero.fluent3d_finalists run --label pcA --designs N2_power N3_balanced N4_ripple --reference --no-video
```

**What it does, with no input needed:**
1. **Skips what is already done.** The baseline reference is reused. Any design and TSR whose `status.json` says `"finished": true` is skipped, and a design whose case file is already prepared is not re-meshed.
2. **Meshes each remaining design** in Fluent Meshing:
   - watertight workflow;
   - 6 mm blade faces;
   - 6 boundary layers, first height 1.5 mm;
   - poly-hexcore fill.
   A new safety check refuses a broken mesh before it reaches the solver. If a design's CAD can't be meshed, the runner rebuilds it with a ruled loft (amendment A20) and logs `loft_<name>`.
3. **Runs TSR 1.25, then TSR 1.5:**
   - 2° time steps, 15 iterations per step;
   - 6–8 revolutions, stopping when the mean Cp of the last 3 revolutions is within 0.01 of the previous 3.
4. **Commits and pushes** `status.json`, `torque.out` and `queue_status.json` after each run. If the push fails, it prints a warning, keeps the commit locally and carries on. That's fine; see section 8.

**Time:** about 2.5–3.5 h per run without videos. That is an estimate from the main PC's GPU runs. With up to 6 runs, it takes up to about a day. Keep the PC plugged in and awake (disable sleep), and don't close the PowerShell window.

## 7. If the PC restarts or a run crashes
1. Find the run that didn't finish: its `status.json` doesn't have `"finished": true`.
2. **Delete that run's folder** `output/rotor_validation/finalists/<name>/runs/<name>_tsr<TSR>_gpu` and its `.log` file. Don't try to resume it: a resumed run loses its earlier torque history.
3. Close leftover Fluent processes (`fluent.exe`, `cx2610.exe`) in Task Manager.
4. Run the **same command** from section 6 again.

## 8. How to check it's working
- **Mesh:** `output/rotor_validation/finalists/<name>/mesh_<name>/mesh_B6.log` should end with a cell count of about 400,000–550,000, then `REGION CHECK` and `WROTE` lines. About 200,000 cells means the wrong mesh.
- **Progress:** `output/rotor_validation/finalists/<name>/queue_status.json`.
- **Each finished run:** `output/rotor_validation/finalists/<name>/runs/<name>_tsr<TSR>_gpu/status.json` should contain:
  - `"finished": true`;
  - `"settled": true`;
  - a `cp_per_rev` list of 6–8 values.

## 9. What to send back
- **If the push worked:** nothing extra; the results are in git.
- **If not:** zip and send only these:
  - `output/rotor_validation/finalists/reference_pcA/reference_check.json`;
  - every `output/rotor_validation/finalists/*/runs/*/status.json` and `torque.out`;
  - every `output/rotor_validation/finalists/*/queue_status.json`;
  - every `output/rotor_validation/finalists/*/mesh_*/*.log`.

  **Don't** send `.cas.h5`, `.dat.h5`, `.msh.h5`, frames or videos. Keep those on the PC.
- **Also report:**
  - the output of `python -m aero.fluent3d_finalists check`;
  - the output of `git log --oneline -3`;
  - any error messages exactly as printed;
  - any step you had to repeat.
