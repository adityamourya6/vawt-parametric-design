# Disk clean-up candidates (audit 2026-11-23, nothing deleted)

The project folder uses **19 GB**:
- 9.5 GB is the `rotor-eval` worktree;
- 1.8 GB is the git history;
- the rest is the main checkout.

Sizes below were measured on 2026-11-23. "Main" is `C:\Projects\vertical axis windmill cad generator`; "worktree" is `.claude\worktrees\rotor-eval`.

## A. Safe to delete: scratch, logs, superseded videos (about 1.45 GB)
Nothing here is a result. Each item is either a temporary file or a raw log whose content is already summarised elsewhere.

| # | What | Where | Size | Why it is safe |
|---|---|---|---|---|
| A1 | Raw XFOIL console logs, 666 files named `xfoil.log` | worktree `output/ordering_test`, `output/helical_qblade`, `output/profile_polars` | 695 MB | Console output of polar runs. The polars (`.plr`, JSON) are kept; single logs reach 90 MB. |
| A2 | Short videos from before the full-revolution re-render: `frames_short/` folders and `*_movie_short.mp4` | worktree `output/rotor_validation/20261121/fluent3d/runs/*` | 287 MB | Replaced by the full-revolution videos. These are the 140° clips you flagged. |
| A3 | Fluent scratch: `FM_*` work folders, `cleanup-fluent-*.bat`, `*.trn` transcripts | worktree `output/rotor_validation/**` and worktree root | 256 MB | Fluent's own temporary files. **Delete only after** the current Fluent queue and the strut pilot finish. |
| A4 | `tmp/` (includes `tmp/support_coverage`, 126 MB) | main | 202 MB | Git-ignored scratch folder. |
| A5 | SolidWorks lock files `~$*.SLDPRT` (8 files) | main `output/castelli_baseline`, `output/corrected/*`, `output/variant_2blade`, `output/helical_supports/g1repeat1109*`, `reports/helical_baseline/source_sketches` | under 1 MB | Stale lock files. **Close SolidWorks first.** |
| A6 | Root clutter: `__pycache__/`, `fluent-0-error.log`, `fluent-2026112*.trn`, root `cleanup-fluent-*.bat`, the `*_console.log` files in the main root | both | about 5 MB | Caches and console logs of finished runs. |
| A7 | Raw reference-case run folders `distributed/refcase_*` | worktree | 4 MB | Their results are kept in `distributed/refcheck_*.json`. |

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
| A (safe now) | about 1.45 GB |
| B (superseded CFD states) | about 0.77 GB |
| C (your decision) | about 3.5 GB |
| D (sparse checkout, no loss) | about 4.8 GB |
| **All of A–D** | **about 10.5 GB of the 19 GB** |
