# Source-supported low-Mach conditioning trial

The current Mach0.06 Roe/implicit case omits LOW_MACH_PREC. The pinned SU2 v8.6.0 CConfig registration sets its default to false. LOW_MACH_CORR is a different, also default-false option and is not part of this trial.

The inspected CEulerSolver::PrepareImplicitIteration enables its preconditioning object when LOW_MACH_PREC is true (or the separate Turkel flux is selected). The inspected base implementation then inserts a block pseudo-time diagonal rather than scalar V/dt. The displayed RHS remains minus the algebraic residual. The matrix parameter in SetPreconditioner is min(1,max(max(M_local^2,1e-10),0.2*M_infinity^2)) at the default upper coefficient; the similarly named minimum coefficient is not used in this displayed matrix formula. Do not substitute the template's option description for the actual source expression.

This supports one matched-start numerical-conditioning test. It does not establish that low-Mach stiffness caused the failure, that eventual unpreconditioned convergence is impossible, or that the two finite-iteration trajectories should match. No flux scheme, physical input or acceptance criterion will be changed.

The predeclared comparison starts both branches from the preserved702-update checkpoint. Run100 updates each at fixed CFL2 with explicit LOW_MACH_PREC=NO/YES. Retain the same mesh, executable, SST-LM, Reynolds/Mach/angle/inflow/reference settings, one thread and20-iteration cap. Record full forces/residuals/linear effort, finite/sign endpoint checks and wall evolution. A100-update branch cannot pass the existing three100-window screen; apparent improvement is a reason for a longer qualification trial, not a polar release. A failed candidate remains evidence and is not promoted.

audit.json archives tagged primary-source URLs, full-file SHA256 identities and line-numbered excerpts from config_template.cfg, CConfig.cpp, CEulerSolver.cpp and CFVMFlowSolverBase.hpp. Case identity, default registration, preconditioner activation, parameter formula and block insertion were checked against those excerpts. This is source-path evidence, not an exhaustive call-graph review or proof of binary/source equivalence. The executable remains separately pinned by its recorded hash.

Primary sources: https://github.com/su2code/SU2/blob/v8.6.0/Common/src/CConfig.cpp and https://github.com/su2code/SU2/blob/v8.6.0/SU2_CFD/src/solvers/CEulerSolver.cpp . No new CFD was run for this audit. All aerodynamic and actual-design eligibility flags remain false.
