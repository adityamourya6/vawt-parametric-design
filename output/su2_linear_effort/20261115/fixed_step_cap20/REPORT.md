# Fixed-step pilot with full coupled histories

Both 101-update runs share the original 5,004-update checkpoint, one thread, pinned executable and mesh, physical model, and global linear cap 20. Saved case options differ only in CFL_NUMBER: 25.393 versus 100.0. Numerical completeness and pair fingerprints are checked separately from aerodynamic validity.

| Endpoint diagnostic | Fixed CFL 25.393 | Fixed CFL 100 |
|---|---:|---:|
| Density log RMS | -11.210910 | -10.901018 |
| Intermittency log RMS | -5.659554 | -6.323688 |
| Transition Reynolds log RMS | -3.634735 | -3.499515 |
| Flow steps missing 1e-6 inner target | 0 / 101 | 101 / 101 |
| Maximum flow linear iterations | 12 | 20 |
| CL | 0.6127115202 | 0.6115024898 |
| CD | 0.01107509584 | 0.01095464123 |

The higher CFL does not provide a sustained improvement in the transition Reynolds residual over this short window, and drag continues drifting. Its flow inner solve is capped, so this pair cannot establish the effect of a fully resolved high-CFL step. The original intent to provide sufficient cap headroom succeeded at CFL 25.393 but failed at CFL 100; this limitation is retained rather than hidden. Next increase only the high-CFL linear cap in a short matched prefix comparison before choosing a longer continuation.

The versioned source supports a scalar stepping hypothesis, described in SCALAR_TIMESTEP_FINDING.md. That inference does not establish a runtime defect in the prebuilt binary. The chart comparison.png was rendered and inspected; it shows the high-CFL transition residual oscillation and ongoing drag evolution. The focused SU2 suite has 26 passing tests, including pair differences, exact inputs and replay of target-miss counts. Neither case is converged or physically validated.
