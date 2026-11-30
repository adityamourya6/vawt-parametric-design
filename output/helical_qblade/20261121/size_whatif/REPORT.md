# What-if: the same helical rotor scaled up at 6 m/s (information study)

Date: 2026-11-21. Scope: [SCOPE.md](SCOPE.md), written and pushed before the runs, no gate. Code: `aero/size_whatif.py`. Data: `results.json`.
- 18 new runs. All are periodic, and none reached the circulation cap.
- The first 5 hybrid runs ran on the AMD iGPU; the remaining 13 (the last hybrid run plus all 12 XFOIL-only runs) ran on the RTX 3060. The two devices agree to 1e-6 (`device_check.json`).
- k = 1 is the existing 6 m/s wind-sweep result.

![Cp vs size](cp_vs_size.png)

| Polar route | Size k (diameter) | TSR 1.0 | TSR 1.5 | TSR 2.0 |
| --- | --- | ---: | ---: | ---: |
| Hybrid (XFOIL attached + Sheldahl stall) | 1 (0.27 m) | −0.265* | −0.710* | −1.679 |
| | 2 (0.54 m) | −0.197 | −0.584 | −1.122 |
| | 3 (0.80 m) | −0.177 | −0.523 | −1.027† |
| | 4 (1.07 m) | −0.182 | −0.524† | −1.042† |
| XFOIL-only (stall delayed, optimistic) | 1 | +0.044 | +0.008 | −0.191 |
| | 2 | +0.058 | +0.065 | −0.058 |
| | 3 | +0.086 | +0.132 | +0.002† |
| | 4 | +0.104 | **+0.156** | +0.017† |

\* The circulation cap was reached (k = 1 only).
† Blade Re is above the highest polar table (2e5), so QBlade clamps to it. The flattening from k = 3 to k = 4 is therefore partly an artefact.

Approximate blade Re = TSR·U·c/ν ≈ 4e4·TSR·k: about 1.2e5 at k = 2 and TSR 1.5, and 1.8e5 at k = 3. (The first version of the runner computed this label wrongly and has been corrected. The Cp values were unaffected.)

## Findings
1. **Size helps, but not enough under realistic stall.** On the optimistic polar, Cp rises from 0.01 to 0.16 at TSR 1.5 between k = 1 and 4. On the hybrid polar it improves from −0.71 to −0.52 but **stays negative at every size and TSR**.
2. **The routes still disagree by about 0.3–1.0**, even at Re 1e5–2e5. There, the measured NACA 0018 data roughly matched the hybrid's Clmax, but showed it stalling 3–5° early, which makes the hybrid pessimistic.
3. **The design runs at TSR 1–2, so the blades are deeply stalled for much of each revolution.** The peak angle of attack is about arcsin(1/TSR): 42° at TSR 1.5 and 30° at TSR 2. Results therefore hinge on post-stall data, which is the least certain part of any polar. Efficient Darrieus rotors run at TSR 3–5, where angles stay below about 15°.
4. Taken together with the lower-solidity what-if:
   - **lower solidity alone** fails, because drag dominates at low Re;
   - **larger size alone** fails, because the high solidity keeps the rotor at low TSR in deep stall.
   
   **The combination is untested:** larger size *and* lower solidity, which together would allow TSR 3+ at Re above 1e5.

## Limits
- These are hypothetical geometries: no CAD, envelope, structure or support checks.
- QBlade is unvalidated for helical blades, and neither polar route is measured-qualified below 1e5.
- Above 2e5, the polars are clamped.

No CAD, approved bounds or optimiser setting was changed.
