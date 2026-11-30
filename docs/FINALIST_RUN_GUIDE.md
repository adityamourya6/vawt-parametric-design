# Running the Fluent finalists

Superseded by **[TEAMMATE_SIMULATION_GUIDE.md](TEAMMATE_SIMULATION_GUIDE.md)** (2026-11-25), which has the full settings, the files to import and the PC split. In short:

- **9 finalists**, run by teammates. The main PC runs none.
  - **PC A:** N2_power, N2_ripple, N3_balanced, N4_ripple.
  - **PC B:** N2_balanced, N3_power, N3_ripple, N4_power, N4_balanced.
- Each design is run at TSR 1.25 and 1.5, blades only, with the same settings as the baseline. Each PC first reruns the baseline at TSR 1.25 as a reference check (±0.005 in Cp).
- Automated route:

  ```powershell
  python -m aero.fluent3d_finalists run --label pcA --designs N2_power N2_ripple N3_balanced N4_ripple --reference
  ```

  On PC B, use `--label pcB --designs N2_balanced N3_power N3_ripple N4_power N4_balanced`.
