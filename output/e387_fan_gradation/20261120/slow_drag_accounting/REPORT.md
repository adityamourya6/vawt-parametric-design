# Which forces account for the slow E387 drag drift?

Endpoint differences use the same physical wall nodes on both meshes. Updates 201 and 301 bracket 100 updates. This endpoint difference and the relative span of the final 100 history records are distinct quantities.

| Mesh and updates | Total drag change | Pressure | Tangential skin friction | Remainder |
|---|---:|---:|---:|---:|
| original, 51-301 | -0.17110892 | -0.00175222 | -0.16933406 | -0.00002264 |
| original, 201-301 | -0.02709263 | -0.00176246 | -0.02532708 | -0.00000310 |
| fixed_exterior, 51-301 | -0.17108835 | -0.00173363 | -0.16933285 | -0.00002186 |
| fixed_exterior, 201-301 | -0.02706721 | -0.00173724 | -0.02532867 | -0.00000130 |

From updates 201 to 301 the signed wall-shear share of the drag change was 93.48% (original) and 93.58% (fixed_exterior).

Original mesh, updates 201 through 301

| Chord range | Signed pressure drag change | Share of absolute nodal change |
|---|---:|---:|
| x/c < 0.1 | -0.00283892 | 71.04% |
| 0.1 to <0.7 | 0.00027070 | 20.41% |
| 0.7 to <0.95 | 0.00076815 | 6.72% |
| x/c >= 0.95 | 0.00003763 | 1.83% |

The remainder includes traction components and export precision or staging differences. All twelve snapshots were checked against their archived identities. Pressure and total endpoint coefficients were checked against the printed lift, drag and moment to 1e-6 absolute. These diagnostics describe numerical evolution. They provide no validated aerodynamic coefficients.
