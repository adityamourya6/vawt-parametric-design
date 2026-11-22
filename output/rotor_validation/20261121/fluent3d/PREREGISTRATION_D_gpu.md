# Amendment D: GPU solver speed and agreement test

Written 2026-11-22, before any GPU run. User decision: "Yes, test it" (question: can the runs go faster on the GPU).

## Facts checked before writing
- **Hardware:** NVIDIA GeForce RTX 3060 Laptop GPU, 6 GB (`nvidia-smi`).
- **Software:** the Fluent 2026 R1 Student install contains the native GPU solver (`fluent26.1.0/addons/gpuapp/cromwell`, with CUDA runtime libraries).
- **Not known:**
  - whether the Student licence allows the GPU solver;
  - whether that solver supports this set-up (sliding mesh, coupled, SST k-omega with wall functions, double precision);
  - its speed on this GPU.

## Test (`aero/fluent3d_gpu_bench.py`, run by the queue after the Cheng pictures)
- **Starting state:** the saved Cheng mesh-B state after revolution 3 (`runs/chengB6_tsr1.46_d2/latest.cas.h5`), read and never overwritten.
- **Settings:** same as the campaign. Omega for TSR 1.46 at 9.12 m/s, 2° steps, 15 iterations per step, no residual stop.
- **Runs:**
  - 20 time steps on the GPU solver (`fluent 3ddp -gpu`);
  - then the same 20 steps from the same state on the CPU solver (`-t4`).
- **Recorded:** wall seconds per step, plus torque per step as Cq = Q/(0.5 ρ U² · 2RH · R).

## Pass rule (all three needed)
1. **Speed-up** (CPU s/step ÷ GPU s/step) ≥ 2.
2. **Mean torque:** |mean Cq_GPU − mean Cq_CPU| over the 20 steps ≤ 0.005.
   - This equals ΔCp ≤ 0.0073 at TSR 1.46, under one fifth of the Cheng gate tolerance (0.04).
3. **Per-step torque:** RMS per-step ΔCq ≤ 0.01.

## Consequences
- **Fail, or the GPU solver doesn't start or rejects the set-up:** the queue stays on CPU, and the reason is reported.
- **Pass:** nothing switches automatically. A further amendment is written before any design run uses the GPU. It requires a 3-revolution Cheng rerun on the GPU solver so the design numbers stay covered by a Cheng check on the same solver.
- **Scope of a pass:** 20 steps (40°) of agreement show short-run equivalence only, not equivalence over whole revolutions.
