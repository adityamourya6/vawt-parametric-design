# E387 residual maps after the matched freestream comparison

Each case took one isolated diagnostic update from its own verified 301-update endpoint. The two configurations differ from their own sources only in restart selection, iteration count and output format. All inner targets were met. Six raw volume residual RMS measurements agree with their own history values to within 6.02e-08 log units.

| Raw squared residual downstream of x/chord = 1.2 | Original mesh | Revised mesh |
|---|---:|---:|
| Density | 26.95671% | 99.99997% |
| Intermittency | 94.29992% | 98.38465% |
| Transition Reynolds number | 83.20290% | 99.85124% |

On the revised mesh, the density and intermittency peaks coincide at (6.82205, 0.74117) in chord units. The original density peak is near the trailing edge at (1.00000, -0.00099). The revised transition Reynolds number peaks farther downstream at (8.76167, 1.60894). The upper fan box contributes less than 2e-12 of the revised squared density residual.

These are shares of a stored algebraic residual on one diagnostic update, not shares of physical error. The meshes and their developed flow states differ. The fan rebuild can remesh the outer domain. The result identifies a downstream numerical problem on the revised case and supplies no causal attribution to the three moved triangle vertices. Keep the original mesh as the reference and exclude the revised coefficients from DMS.
