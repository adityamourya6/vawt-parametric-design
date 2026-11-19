# Trailing-edge and transition-transport audit

Completed 2026-11-19, without running CFD or changing the protected endpoint. Input hashes and tagged SU2 v8.6.0 source hashes/line ranges are in analysis.json. This audit follows the verified isolated endpoint602-to603 residual export.

## What the retained fields show

The largest density-residual node is just above the trailing edge at (1.002040, .005397794). Its nondimensional density changes from1.001604 to1.000943 over the isolated update; transition-Re changes1104.219 to1159.560. Local flow and turbulence pseudo-steps are both .0333659. Its four immediate mesh neighbors span transition-Re1092.214 to1156.027. This evolving region is not a stationary endpoint.

The largest transition-Re-residual node at (7.001046,1.852246) is an interior node, not a farfield-boundary node. Transition-Re changes1247.041 to1244.244, intermittency .985305 to .985130, with local flow/turbulence pseudo-step70.19951. Its seven immediate neighbors span transition-Re1103.620 to1278.563. Maximum incident endpoint contrast is11.3020%, defined as abs(q_i-q_j)/max(abs(q_i),abs(q_j),1e-12). This measures contrast, not a gradient, reconstructed-face overshoot or truncation error. The next two largest transition-Re-residual nodes are also interior nodes, with pseudo-steps101.3468 and96.48603. Local pseudo-steps are nondimensional solver quantities, not physical sample intervals.

Across all nodes, the single-update relative point-L2 changes are3.60139e-5 for density, .00384899 for intermittency, .00232383 for transition-Re and .000111752 for omega. Maximum absolute transition-Re change is78.9140. These changes and the pre-update residual fields must not be treated as a same-stage term balance.

The trailing-edge box contains250 nodes with negative streamwise velocity reconstructed from the exported momentum/density, out of15567 nodes in that box. This is an unconverged snapshot; it does not establish a converged separation bubble or physical unsteadiness. Primitive velocity and momentum/density differ by at most4.20816e-8 in Euclidean norm, consistent with the output precision. This agreement does not establish stage equivalence for every field or residual.

## What the implementation permits

The tagged CTransLMSolver constructor sets intermittency clipping bounds to[1e-4,5] and transition-Re bounds to[1e-4,1e15]. No exported node is outside those bounds. Two intermittency values exceed1 (maximum1.011345) and two are at the lower bound. Values above1 do not by themselves identify a clipping violation. Clipping counts in the updated state cannot identify how many attempted increments were clipped internally.

For freestream turbulence intensity .0006 (fraction), the constructor uses .06 percent and prescribes ghost transition-Re1173.51-589.428*.06+.2196/.06^2 =1199.14432, with ghost intermittency1. The96 farfield boundary nodes span transition-Re1193.689 to1257.630 and intermittency .8817161 to .9999982. The boundary code supplies a ghost state to a convective flux; it is not a requirement that every boundary node equal that ghost state, especially at outflow. These differences alone do not prove a broken boundary condition.

Current scalar transport uses MUSCL_TURB=YES and SLOPE_LIMITER_TURB=NONE. CConfig::SetGlobalParam assigns these same options to LM; common scalar preprocessing and edge flux reconstruction consume the selected scalar limiter. Thus turning on SLOPE_LIMITER_TURB changes both SST and LM reconstruction. It is one configuration change with coupled effects, not an LM-only experiment. The existing flow limiter remains separate.

The stored LM net residual includes convection, diffusion and model sources. Available exports do not separate those terms or expose the actual reconstructed face states, source-Jacobian terms or attempted clipped updates. Neither large adjacent contrasts nor local time steps establish which term causes persistence. Tagged source tracing is not independent proof that the installed binary was built from exactly that source tree.

## Next controlled test

Hypothesis: unbounded second-order scalar reconstruction contributes to the persistent downstream transition residual and coupled transient behavior. Compare NONE against VENKATAKRISHNAN for SLOPE_LIMITER_TURB, retaining MUSCL_TURB=YES and all flow/physics/mesh/CFL/linear settings, from the same protected native602 input. Keep the original control unchanged. Ten updates per branch are sufficient only for a bounded feasibility/progress probe, not convergence or performance validation.

Register all stopping rules and progress screens before running. Require zero inner-target misses, finite/sign endpoints, exact inputs and only the declared config difference. Compare final-three mean log residuals with the control. Do not infer a convergence speedup from changed operators or promote a short-probe coefficient. Any positive result must still meet the original full stationarity criteria and later mesh/experimental validation. A failed probe should close this hypothesis at this state/budget rather than trigger automatic longer continuation.

## Verification scope

Two focused tests pass: mesh adjacency excludes quadrilateral diagonals and uses a scale-defined contrast fixture; independent native/export differences, bound counts, protected hashes and no-release flags reproduce the archive. The prior four residual-export tests also pass. No new CFD, optimizer data, production settings or physical accuracy claim was released. AC remains deferred.

Reproduce the audit into a new directory:

```powershell
python -m aero.e387_hotspot_transport_audit output/e387_hotspot_transport/new_audit
python -m unittest discover -s tests -p 'test_e387_hotspot_transport_audit.py' -v
```

Primary source references are pinned to v8.6.0 with exact line ranges and hashes in analysis.json: [LM solver](https://github.com/su2code/SU2/blob/v8.6.0/SU2_CFD/src/solvers/CTransLMSolver.cpp), [shared scalar solver](https://github.com/su2code/SU2/blob/v8.6.0/SU2_CFD/include/solvers/CScalarSolver.inl), [configuration routing](https://github.com/su2code/SU2/blob/v8.6.0/Common/src/CConfig.cpp), and [scalar edge reconstruction](https://github.com/su2code/SU2/blob/v8.6.0/SU2_CFD/include/numerics/scalar/scalar_edge_flux.hpp).
