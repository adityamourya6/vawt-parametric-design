# E387 trailing-edge mesh comparison

Increasing the fan setting from 7 to 28 reduced the largest neighboring-cell area ratio in the registered box by 41.0%. The candidate misses both predeclared limits and is ineligible for the paired flow test.

| Geometry measure | Control | Candidate | Criterion |
|---|---:|---:|---|
| Maximum adjacent-cell area ratio | 11.5113 | 6.7939 | At most 4 and at most half the control |
| 95th percentile of the area ratio | 4.0749 | 2.3075 | Descriptive |
| Global minimum scaled corner | 0.20210 | 0.10258 | At least 0.10 |
| Maximum first-cell height, chord units | 0.0000100 | 0.0000100 | At most 0.0000105 |
| Nodes | 175775 | 176956 | At most 400000 |

All wall and farfield points match the archived coordinates exactly. Both meshes pass the topology screen. Eight archived inputs retain their SHA-256 identities. The original fan7 byte replay failed. The separate, prospectively adopted geometry-equivalence check passed before fan28 was generated (see control_audit.json and amendment.json).

No CFD was run. The test measured cell spacing. It provides no convergence or physical accuracy result. The candidate also reduces the global minimum corner quality, leaving little margin above the minimum. The next diagnostic is to identify the two cell types responsible for the remaining jump using the meshes already archived here.

![Upper trailing-edge mesh detail](fan_mesh_comparison.png)

## Which cells produce the remaining jump?

| Shared edge between | Control maximum | Fan28 maximum | Control edges above 4 | Fan28 edges above 4 |
|---|---:|---:|---:|---:|
| Two quadrilaterals | 11.51 | 3.36 | 11 | 0 |
| Quadrilateral and triangle | 4.60 | 6.79 | 9 | 9 |
| Two triangles | 7.09 | 6.11 | 3 | 2 |

The fan change brings every quadrilateral-to-quadrilateral edge in the box under 4. At the new worst edge, the quadrilateral area is 7.4195e-8 chord squared and the adjoining triangle area is 1.0921e-8. Further subdividing the smaller triangle at this interface could worsen the ratio. The next geometry test can hold all quadrilateral and boundary vertices fixed and redistribute only nearby interior triangle vertices. Recheck every adjacent edge, including the edge of the modified patch, and the whole-mesh corner and topology tests. Local size ratios alone cannot identify the cause of the CFD stall.

The independent interface count recovers all 451 control and 608 candidate shared edges and agrees with each original peak within 1e-8 relative tolerance. Areas were computed after translating the vertices to a local origin.

## Single-apex feasibility experiment

Moving the free triangle vertex at node 150821 by 8.398e-5 chord in each coordinate can reduce the maximum over its 14 affected edges from 6.794 to 4.00000000000031. All seven incident triangles retain positive area. The remaining window peak is 6.115. This trial was evaluated in memory and uses a numerical tolerance; it does not pass the original whole-window gate.

For one moving vertex, signed polygon areas are affine in its two displacement components. Enforcing positive area and both area-ratio inequalities on each affected edge gives a linear feasibility problem. An independent polygon calculation checks the displacement returned by the solver. Three analytic regression tests pass.

## Verified triangle patch

Three interior triangle vertices were repositioned. Every boundary and quadrilateral coordinate, all cell connections and every other node match fan28 exactly in the reloaded file. The maximum ratio across the 608 examined edges is 3.9500, down 65.7% from the original 11.5113. All 37 affected shared edges pass the safeguard. The global minimum scaled corner is 0.10258, the largest first-cell height is 1.0000e-5 chord, and the full mesh contains one connected fluid region. The geometry development screen passes. A separately registered three-update SU2 startup check uses the archived freestream control. See triangle_patch/analysis.json and triangle_patch/startup_protocol.json.

## SU2 startup check

At Reynolds number 200000, Mach 0.06 and 2.04 degrees incidence, the patched mesh completed three updates from freestream in 43.9 seconds. The solver configuration matches the archived control byte for byte. Flow, turbulence and transition met their inner-solver targets in every update. The endpoint native and wall field checks passed. The first minimum local pseudo-time step decreased from 1.662e-5 to 1.919e-6. Startup success leaves the steady lift and drag question open.
