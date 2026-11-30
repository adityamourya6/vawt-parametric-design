# Disk clean-up candidates (audit 2026-11-23, nothing deleted)

The project folder uses **19 GB**:
- 9.5 GB is the `rotor-eval` worktree;
- 1.8 GB is the git history;
- the rest is the main checkout.

Sizes below were measured on 2026-11-23. "Main" is `C:\Projects\vertical axis windmill cad generator`; "worktree" is `.claude\worktrees\rotor-eval`.

## A. Safe to delete: scratch, logs, superseded videos (about 1.32 GB, re-checked)
**Re-check, 2026-11-23** (`scratchpad/cleanup/audit_a*.py`). Every file in A was checked for three things:
1. **No CAD file in A.** The only CAD-type entries are the 8 SolidWorks `~$` lock files, which are not models.
2. **Git status:** not tracked, except 60 XFOIL logs that are committed evidence. Those are now **excluded**.
3. **References:** no tracked report, plan, script or JSON names any file left in A. The `tmp/` report-building folders are now **excluded**, because the PDF and deck build scripts write there.

| # | What | Where | Size | Why it is safe |
|---|---|---|---|---|
| A1 | Untracked raw XFOIL console logs, 606 files named `xfoil.log` | worktree `output/ordering_test`, `output/helical_qblade`, `output/profile_polars` | 666 MB | Console output only; the polars are kept. **Keep** the 60 tracked logs in `output/rotor_validation/20261121/cheng_helical/polars/xfoil/`. |
| A2 | `frames_short/` folders and `*_movie_short.mp4` | worktree `output/rotor_validation/20261121/fluent3d/runs/doe1105base_tsr1.25_gpu`, `doe1105base_tsr1.5_gpu`, `doe1105c02_tsr1.25_gpu`, `doe1105c02_tsr1.5_gpu`, `doe1105c08_tsr1.25_gpu` | 287 MB | The old 140° clips. Checked: each of these 5 runs has its full-revolution video and `frames/` folder. |
| A3 | Fluent scratch in finished folders: `FM_*` Meshing task folders (intermediate `TaskObject*.msh.h5`), `cleanup-fluent-*.bat`, `*.trn` | worktree `output/rotor_validation/20261121/**` and worktree root | about 232 MB | The finished meshes are kept as `mesh_*/<name>_B*.msh.h5`. The 2026-11-23 folders (26 MB, active Fluent work) are **excluded until** the queue and the strut pilot finish. |
| A4 | `tmp/support_coverage/` (one random-named folder per coverage run) and empty `tmp/tmp18n3g1yz`, `tmp/review_academic` | main | 124 MB | Temporary workspace of `tools/check_support_coverage.py`; the archived meshes and CSVs are in `output/helical_supports/*`. **Keep the rest of `tmp/`** (`pdfs`, `ppt`, `blueprint_pdf`, `review_user_deck`, `pdf_review_deps`, `e387_*`, small scripts; about 79 MB): the PDF and presentation build scripts use it. |
| A5 | SolidWorks lock files `~$*.SLDPRT` (8) | main `output/castelli_baseline`, `output/corrected/*`, `output/variant_2blade`, `output/helical_supports/g1repeat1109*`, `reports/helical_baseline/source_sketches` | under 1 MB | Lock files, not models. **Close SolidWorks first.** The models next to them are kept. |
| A6 | `__pycache__/` (463 files), `fluent-0-error.log`, root `fluent-*.trn` and `cleanup-fluent-*.bat`, the `*_console.log` files in the main root | both | about 6 MB | Python caches and finished-run console logs; none is cited anywhere. |
| A7 | `distributed/refcase_*/` raw reference-case folders | worktree | 4 MB | Results are kept in `distributed/refcheck_*.json`. |

## B. Superseded CFD states (about 0.77 GB)
The numbers from these runs stay in `status.json`, the torque files and the reports. Deleting the large `.h5` files only removes the ability to restart or re-render these particular runs.

| # | What | Size | Superseded by |
|---|---|---|---|
| B1 | CPU-solver Cheng runs: `runs/cheng_tsr1.46_d2/*.h5`, `runs/chengB6_tsr1.46_d2/*.h5` | 544 MB | The GPU Cheng run `runs/chengB6_tsr1.46_gpu` (amendment E). |
| B2 | First Cheng mesh and its cases: `mesh_cheng/cheng_fine.msh.h5`, `solve_cheng/*.cas.h5` | 223 MB | Mesh B (`mesh_cheng_B`). |

All B paths are under worktree `output/rotor_validation/20261121/fluent3d/`.

## C. Your decision: permanent loss, not in git (about 3.5 GB)
| # | What | Where | Size | Note |
|---|---|---|---|---|
| C1 | E387/SU2 solver fields and meshes (`.su2`, `.vtk`; git-ignored), mainly `e387_fan_gradation`, `e387_flow_update_probe`, `su2_linear_effort`, `e387_endpoint_residuals`, `e387_boundary_mesh` | main `output/e387_*`, `output/su2_*` | about 3.0 GB | From the E387 airfoil / SU2 study on branch `experiment/e387-fixed-exterior`. The project moved to QBlade + Fluent. Delete only if that study is closed; the reports and summary JSON are tracked in git. |
| C2 | Remaining ordering-test polar and case folders (after A1) | worktree `output/ordering_test/20261121/polars`, `cases` | about 0.2 GB | The ordering test is finished and reported. The raw XFOIL work folders could be regenerated. |
| C3 | Untracked SU2 smoke outputs (`restart.dat`, `*.vtu`) | main `output/su2_convergence/20261111`, `output/su2_low_re/20261111`, `output/su2_backend/20261111` | about 0.1 GB | Untracked leftovers of SU2 smoke runs. |

## D. Space without deleting anything (about 4.8 GB)
The worktree holds a second working copy of tracked outputs that this work does not use:
- `output/e387_*`: 3.6 GB;
- `output/su2_*`: 1.2 GB.

They also exist in the main checkout and in git history. A git sparse-checkout in the worktree, excluding `output/e387_*` and `output/su2_*`, frees about 4.8 GB with no data loss. Git can restore them at any time.

## E. Keep (not candidates)
- **Native CAD references**, which AGENTS.md requires to be preserved:
  - `output/verified_assembly/`;
  - `reports/helical_baseline/source_sketches/`;
  - `output/native_loft_reconstruction/`;
  - `output/helical_supports/`;
  - `output/helical_rotors/`;
  - `output/castelli_baseline/`, `output/variant_2blade/`.

  All CAD files in the main checkout together come to only about 126 MB, so old CAD models are not where the space is.
- **Current Fluent GPU runs, meshes and cases** (`20261121/fluent3d/runs/*_gpu`, `mesh_doe1105*`, `mesh_cheng_B`, `20261123/fluent_three`, `strut_pilot`).
- `output/screening/cases_v2` (40 MB): QBlade histories behind the 64-design screen and the BO run.
- All reports, `*.json` results, plans and code.

## Totals
| Group | Space |
|---|---|
| A (safe now, re-checked) | about 1.32 GB |
| B (superseded CFD states) | about 0.77 GB |
| C (your decision) | about 3.5 GB |
| D (sparse checkout, no loss) | about 4.8 GB |
| **All of A–D** | **about 10.4 GB of the 19 GB** |

## Done: group A (2026-11-23)
- **Moved to the Windows Recycle Bin (recoverable): 3,501 of 3,518 files, about 1.31 GB**, plus 825 emptied folders.
- **Space is reclaimed** when the Recycle Bin is emptied.
- **Not moved:**
  - **17 small Fluent transcripts (`*.trn`, about 1.3 MB):** Windows reported them in use by another process.
  - **8 SolidWorks lock files:** SolidWorks is open.
  - **635 excluded files:**
    - 60 git-tracked XFOIL logs;
    - 50 files of the active 2026-11-23 Fluent work;
    - 517 report/presentation build files in `tmp/`;
    - the 8 locks.
- **Verified after:**
  - 0 git-tracked files deleted in either checkout;
  - `output/verified_assembly` intact in both checkouts;
  - the full-revolution videos, all 5 mesh files of the 2026-11-21 campaign and the tracked Cheng XFOIL logs are present;
  - the Fluent queue is still running.
- Groups B–D are untouched.
