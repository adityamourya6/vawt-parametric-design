# Diagnostic: QBlade sensitivity to the number of blade stations (labelled, no gate)

Written before any run. Prompted by external advice recommending 25–40 stations. Our QBlade design runs use 17.

- **Designs:** baseline, C02 and C08, with parameters taken from their accepted-section files.
- **Geometry:** the project's Python geometry export (`aero.geometry.export_geometry`) at **17 and at 33** stations. Using one source for both counts isolates the station count.
- **QBlade set-up:** the screening set-up (`aero/screen_evaluator.py`: LLFVW, OYE, 2-point off, unwrapped stations, Sheldahl NACA 0015, 20 panels, 24 revolutions, 6 m/s). Only the two comparison points, tip speed ratio 1.25 and 1.75.
- **Reported:** Cp(33) − Cp(17) per point. As a sanity check, the Python export at 17 stations is also compared with the native-CAD accepted sections already run (`../qblade_three_designs.json`).
- **Reading:**
  - |Δ| ≤ 0.01 at every point: station count is not a significant error source.
  - Larger: future QBlade runs use 33 stations, and the comparison with Fluent uses the 33-station values.
- **Not tested:** Cheng's rotor. Its helix is exactly linear, so extra stations describe the identical blade. Panel count was already checked (±0.02).
