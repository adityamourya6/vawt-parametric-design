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
