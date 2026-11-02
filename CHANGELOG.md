# Project checkpoints

## 2026-11-02 — Mathematical blade baseline

- Prepared the existing project code, reference CAD, presentations, extraction records and reports for the initial Git checkpoint. Commit and push remain pending until Git metadata is writable. Earlier artifacts are historical work; they were not all revalidated during repository setup.
- Reproduced one original helical blade using its two extracted bicubic NURBS side surfaces.
- Added `reproduce_blade.py`, standalone equation coefficients, isolated trimmed-surface IGES, STL/OBJ previews and numerical validation.
- Checked 200 surface points against a fresh rebuilt native CAD export: maximum numerical difference approximately 1.73e-13 mm.
- Checked both longitudinal seams, mesh closure/orientation and grid-refinement volume change (approximately 0.02184%). Native IGES solid import/sewing and a rigorous global mesh-deviation bound remain unverified.
- Established a commit-and-push checkpoint workflow for each successful subsequent step.
