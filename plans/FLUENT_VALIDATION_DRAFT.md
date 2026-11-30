# Draft: Fluent validation case (Phase 1 step 3, used only if needed)

Status: **draft, not preregistered and not run.** It becomes a preregistration only if the QBlade benchmarks (Cheng, Weber) show that no existing polar route qualifies, or later when Fluent is used for the high-fidelity points and the final confirmation.

## Installation check (2026-11-21)
- Ansys Student 2026 R1 (v261) and 2024 R1 (v241) are installed under `C:\Program Files\ANSYS Inc\ANSYS Student`.
- A headless launch (`fluent 2ddp -g -t1 -i smoke.jou`) ran and exited 0, so the licence checks out. The machine has 16 logical cores and 23 GB RAM, with 28 GB free on C:.
- Student limits: about 512k cells according to community reports (not officially confirmed). Older reports also mention a core limit. Both must be confirmed from the solver's own messages on the first real run.
- Fluent posts Product Improvement Program data by default. The user can disable this in the Ansys settings.

## Step A: section validation against measured NACA 0018 (Rogowski et al. 2025)
- **Purpose:** establish whether 2D Transition SST reproduces the low-Re section behaviour (the P1/P2 weakness) *before* it is trusted as a reference.
- **Geometry and mesh:**
  - NACA 0018 with c = 1 and a closed trailing edge; C-grid with the far field at 50c.
  - First cell at y+ < 1 across the Re range; about 150–300k cells, below the student limit.
  - A mesh study on three levels.
- **Physics:**
  - Pressure-based coupled solver with Transition SST (γ–Reθ).
  - Inlet turbulence intensity 0.1% (the tunnel value). The decay of freestream turbulence must be controlled, with the intensity at the leading edge reported.
  - Steady RANS for α ≤ about 8°; transient beyond, with the time-averaged coefficients reported.
  - **Increasing-α continuation**, each angle started from the previous one, to match the measured branch.
- **Re and α:** 5e4, 1e5 and 1.6e5; α from 0° to 20° in 1° steps (0.5° near stall).
- **Comparison values** (from the text of the paper only, `references/aero/rogowski2025_naca0018/stated_values.json`):
  - Clmax and its angle: 0.435 at 3° (5e4), 0.926 at 12.04° (1e5), 1.012 at 14.02° (1.6e5).
  - Cd₀ = 0.0084 at 1.6e5.
  - Cd = 0.0294 at 12.04° at 1e5.
- **Candidate gates,** mirroring the existing measured check: |ΔClmax| ≤ 0.15, |Δα*| ≤ 2°, Cd₀ within ±30%.
- **Prior evidence to note:** Rogowski et al. found that their own 2D Transition SST CFD under-predicted lift at 1.6e5, while capturing the drag rise better than XFOIL. **A pass is not assumed.**

## Step B: rotor validation (2D sliding mesh) against the two measured rotors
- **Rotors:**
  - the Weber H-rotor (c/R 0.5, 3 blades, Re about 1e5), the cleaner 2D case;
  - a mid-span 2D slice of the Cheng helical rotor, which is indicative only because the helix is 3D.
- **Set-up:** sliding-mesh rotor zone, about 200–400k cells, 1° time step, at least 15 revolutions, settling checked as for SU2 (≤ 0.01 change over 3 revolutions).
- **Gates:** the same structure as the QBlade benchmarks (peak TSR, peak Cp ± 0.04, RMS ≤ 0.04), with the 2D-vs-3D offset declared in advance.

## Step C: uses after validation
- **Polars:** if Step A passes, Transition SST polars for the project's unwrapped sections replace the XFOIL- and Sheldahl-based routes.
- **High-fidelity points:** if Step B passes, Fluent runs on the teammates' PCs supply the points for the two-fidelity correction (`aero/multifidelity.py`), and later the final confirmation.
