# Station-count diagnostic: result

Scope: [SCOPE.md](SCOPE.md). Code: `aero/station_check.py`. Data: `results.json`.

| Design | TSR 1.25: 17 → 33 stations | TSR 1.75: 17 → 33 stations |
| --- | --- | --- |
| Baseline | 0.0044 → 0.0039 | −0.0089 → −0.0087 |
| C02 | −0.2086 → −0.2111 | −0.4124 → −0.4068 |
| C08 | 0.0151 → 0.0159 | 0.0729 → 0.0729 |

- **Largest change:** |Δ| = 0.0056, below the 0.01 threshold set in the scope. **The station count is not a significant error source**, and QBlade runs keep 17 stations.
- **Sanity check:** the 17-station Python export reproduces the native-CAD accepted-section results exactly (`../qblade_three_designs.json`) at every point.
- **Scope:** QBlade numerical sensitivity only. It says nothing about QBlade's accuracy against measurements or CFD.
