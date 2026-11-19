# E387 initialization and reference-route audit

Completed 2026-11-18. Read-only audit; zero additional CFD updates.

## Findings

The pinned tutorial does not prescribe a preliminary inviscid, fully turbulent or alternative-airfoil solve. Its configuration requests `RESTART_SOL=NO`. Tagged solver constructors initialize the flow from freestream, SST from freestream turbulent kinetic energy and specific dissipation, and LM from freestream intermittency and transition Reynolds number. This establishes the supplied initialization route, not that it is the best route for our different mesh and numerical settings.

The supplied tutorial permits **100,000 iterations** and monitors density to log10 RMS -13, starting its convergence checks at iteration500. That iteration limit is a maximum budget, not a demonstrated time to convergence. The pinned `TestCases/tutorials.py` checks E387 SST at `test_iter=20` with `no_restart=True`. Those short regression values are startup checks, not converged airfoil coefficients. The script's execution mode also differs from our one-thread runs. Neither source promises convergence in301 updates.

## Reference versus current setup

| Item | Supplied SST-LM tutorial | Current CFL20 branch |
|---|---|---|
| Solver/model | Compressible RANS, SST V1994m, LM | Same explicit model selections |
| Mach / Reynolds number |0.06 /200,000| Same |
| Incidence |2 degrees|2.04 degrees|
| Turbulence intensity (fraction) |0.001 =0.1%|0.0006 =0.06%|
| Freestream turbulent/laminar viscosity ratio |Omitted; tagged default10|Explicit1|
| Initial state |Freestream, no restart|Protected warm native state1733|
| Mesh |Official147,496-node mesh|Separate175,775-node measured-geometry development mesh|
| Gradient method |Green-Gauss|Weighted least squares|
| Flow CFL |Initial1; adaptive enabled|Fixed20|
| Low-Mach preconditioning |Omitted; tagged defaultNO|YES|
| Flow update limit |Omitted; tagged default0.2|Explicit0.2 (same effective value)|
| Linear solver / target / cap |FGMRES, LU-SGS,1e-6,5|Same method/target; cap80|
| Iteration budget |100,000 maximum|301 updates from the warm source|
| Reference area |0, solver-computed|Explicit1|

The identical reference-area value is not established by comparing option strings; the full explicit difference map is retained in `audit.json`. Mesh hashes are different. Thus the current run is not an exact tutorial reproduction. These differences were deliberate development choices or reference-condition assumptions, and their presence alone does not identify the convergence cause. In particular, changing them all back simultaneously would confound a diagnosis.

The tutorial's density-only stop differs from our additional force/transition acceptance gates. Those project gates remain unchanged. Restoring the tutorial's early-stop behavior would not by itself qualify a result under the project policy.

## Source-derived scalar initialization

For turbulence-intensity fraction I and freestream speed U, tagged SST initialization is:

`k_inf = (3/2) U^2 I^2`

`omega_inf = rho_inf k_inf / (mu_inf * viscosity_ratio)`

LM initializes `gamma_inf=1`. For the audited intensity branch, with `Tu=100 I` in percent:

`Re_theta_inf = 1173.51 - 589.428 Tu + 0.2196 / Tu^2`

Consequently the tutorial LM initial/farfield transition Reynolds number is1136.5272, versus1199.14432 at our intensity. This correlation result depends only on the specified intensity. For an explicit illustrative normalization U=0.06, rho=1 and mu=3e-7, tutorial k/omega are5.4e-9/0.0018 and current k/omega are1.944e-9/0.00648. These illustrative k/omega values are not measurements of runtime fields. At otherwise fixed rho/mu/U, k changes by factor0.36 and omega by3.6 because both intensity and viscosity ratio differ. This is why the input changes cannot be treated as cosmetic.

## Exact restart lineage

Both latest endpoint files trace back to the fresh measured-mesh run without a source/copy hash mismatch. Recursively verified completed-update counts are:

`0 ->301 ->401 ->702 ->707 ->1008 ->1309 ->1409 ->1710 ->1730 ->1733 ->2034`

Two intervening paths refer to **restart_input.dat**, not their enclosing runs' ending states:

- The cap80 probe reuses the low-Mach comparison's input at702. The cap20 comparison's100 updates are not counted in the selected lineage.
- The recovered scalar comparison reuses the timed-out attempt's input at1309. Its88 interrupted updates are not counted.

The audit distinguishes these aliases from completed endpoints and checks both metadata offsets against the recursively recovered input count. All counted endpoint histories are consecutive, and all counted flow/SST/LM solves meet the1e-6 inner target. The selected lineage does not include the known cap20 low-Mach failure trajectory. All exact state-file hashes, run-metadata hashes and case hashes are retained in `audit.json`.

The total2034 is a count along a branched/restarted numerical ancestry. It is not a2034-update continuous history, physical time, proof of restart-equivalent trajectories or evidence of aerodynamic accuracy. The last301 updates in each latest branch are independently verified as continuous.

## Decision and next bounded check

No required reference initialization stage was found missing, and no broken native-input chain was found. A root cause is not established. The supplied reference also does not justify declaring that the available iteration budget must have been sufficient.

Before a further long continuation, use a **three-update initialization-feasibility check** at identical current CFL20 physical/numerical settings: one freestream start and one warm start from the protected2034 endpoint. Retain complete histories, native/wall endpoints and hashes. Require finite/sign endpoints and zero inner-target misses before considering a longer fresh-start experiment. Keep the original five-miss/nonfinite guard, three-update and300-second per-case bounds. A three-update budget cannot trigger a five-consecutive-miss rule, so any recorded miss must still fail the feasibility decision. The warm branch is a control for the chosen configuration and backend, not a common-state convergence-speed comparison.

Only restart initialization is deliberately varied between this pair; identical budget/output changes apply to both. A finite fresh startup would permit investigating initial-state dependence; it would not show that cold starting is more accurate or will converge faster. A failed cold startup would block extending that route under these settings, without proving the warm state is correct. No force-stationarity claim, parameter optimization, production-default change or new physical model is authorized by this short check.

## Verification and sources

Three focused tests pass: independent arithmetic and intensity units; synthetic failed-run input aliases with offset/tamper rejection; and archived native provenance/non-promotion. Four original tutorial/harness/mesh identities are verified against the prior manifest. Configuration/harness files are re-fetched from the pinned tag and compared; the large mesh uses its previously pinned local hash. Four tagged solver/configuration source files are fetched and checked byte-for-byte against the existing source cache. Excerpts and hashes are retained. Tagged source correspondence is not an independent binary-build equivalence proof.

- [Pinned tutorial configuration](https://raw.githubusercontent.com/su2code/Tutorials/v8.6.0/compressible_flow/Transitional_Airfoil/Langtry_and_Menter/E387/transitional_SST_LM_model_ConfigFile.cfg)
- [Pinned regression harness](https://raw.githubusercontent.com/su2code/SU2/v8.6.0/TestCases/tutorials.py)
- [Tagged SST initialization](https://github.com/su2code/SU2/blob/v8.6.0/SU2_CFD/src/solvers/CTurbSSTSolver.cpp#L113)
- [Tagged LM initialization](https://github.com/su2code/SU2/blob/v8.6.0/SU2_CFD/src/solvers/CTransLMSolver.cpp#L110)
- [Tagged option defaults](https://github.com/su2code/SU2/blob/v8.6.0/Common/src/CConfig.cpp)

Reproduce into a new output directory with `python -m aero.e387_initialization_audit <new-root>` and run `python -m unittest discover -s tests -p test_e387_initialization_audit.py -v`. Existing reference files, CAD and solver states are preserved. No aerodynamic labels are released.
