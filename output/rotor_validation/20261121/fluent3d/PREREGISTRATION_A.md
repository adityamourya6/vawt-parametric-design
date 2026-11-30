# Amendment A (labelled): time step, inner iterations and run length (user-approved, before any result is used)

## Reason
- The first test steps on the Cheng validation rotor took **71 s per time step** at 1° per step with 20 inner iterations.
  - The mesh has 785k cells (about 590k after the blade interiors are removed).
  - The student licence allows only 4 parallel processes.
- With the original settings, that is about 85 h per case, roughly a month for the 9 planned runs.
- Only those 5 start-up steps exist. No Cp result has been computed.

## Changes (everything else in `PREREGISTRATION.md` stands)
1. **Time step: 2° of rotation per step** (previously 1°).
   - **Time-step check:** the Cheng validation case at tip speed ratio 1.46 is also run at 1°.
   - **Time-step uncertainty** = |Cp(1°) − Cp(2°)|. It is added to the mesh uncertainty in the validation gate: |Cp_Fluent − Cp_measured| ≤ 0.04 + mesh uncertainty + time-step uncertainty.
2. **Inner iterations per step:** chosen once, from the first test steps at 2°.
   - The rule is the smallest of {5, 8, 10, 15} at which the continuity residual falls by at least 2 orders within a step (or plateaus earlier).
   - The choice is recorded with the evidence before the run.
3. **Run length:** run until settled, i.e. the mean Cp over the last 3 revolutions differs from the previous 3 by ≤ 0.01.
   - Settledness is checked after every revolution from revolution 6, and the run stops at the first settled check.
   - **Cap: 15 revolutions.** A case that is not settled at 15 is reported as "not settled", with its last value.
4. **Execution:** Fluent and its driver are launched detached from the agent session, with the data saved every revolution so a run can resume.

## Unchanged and declared
- Literature guidelines for VAWT CFD at low tip speed ratio use much finer steps (about 0.1°) and more revolutions (recalled, not re-checked: Rezaeiha et al., 2018). These settings are therefore coarser than best practice. The time-step check exists to measure that error, not to remove it.
- **Inlet turbulence:** intensity 1% (the Cheng tunnel reports ≤ 1.5%), viscosity ratio 10.
- **Air:** Fluent default, ρ = 1.225 kg/m³ and μ = 1.7894e-5 Pa·s (ν = 1.46e-5 m²/s against the planned 1.5e-5; a 3% Reynolds-number difference, declared).
