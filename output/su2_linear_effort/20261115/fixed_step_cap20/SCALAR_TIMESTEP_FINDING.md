# Source-supported transition pseudo-time hypothesis

The official SU2 v8.6.0 source was inspected rather than inferring equation identity from screen order. Hashes, URLs, line ranges and excerpts are retained in scalar_timestep_source.json.

1. CTransLMSolver.cpp initializes transition local CFL from the configured CFL times the turbulence CFL reduction coefficient.
2. CScalarSolver.inl computes the scalar time step as

   `dt_scalar = (CFL_scalar / CFL_flow) * dt_flow`.

3. The inspected CSolver.cpp adaptive-CFL update writes new flow local CFL and turbulence/species local CFL. That update loop does not write transition local CFL.
4. The inspected CIntegration.cpp reset is part of SetDualTime_Solver (physical-time machinery), not evidence that steady LM local CFL follows the adaptive flow CFL each update.

Consequently, if no other steady-path transition-CFL update overrides initialization, raising the displayed adaptive flow CFL from an initial value of one need not accelerate the LM equations: their local pseudo-time scale can remain tied to the initial scalar CFL. Fixed CFL changes the transition initialization as well as the flow step. This is a plausible explanation for the observed benefit of fixed CFL 25.393 over earlier adaptive runs starting from CFL_NUMBER=1.

This remains an implementation-based hypothesis consistent with observed behavior. The prebuilt executable was pinned by hash and banner; a source/binary build identity or instrumented local transition-CFL trace has not been independently established. Do not call this a confirmed solver defect or claim the displayed flow average is a transition-CFL measurement.

The fixed-step pilot retains all-system linear histories. It must report whether the inner flow tolerance is reached at each CFL; raising CFL can require more linear iterations. A case that hits its global cap must be labelled as such rather than described as a fully resolved inner solve.
