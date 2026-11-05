# Bounds-spanning native generation study

Ten frozen sampled designs plus a separately regenerated original default baseline.
The five continuous controls each use ten distinct ranked levels including both
approved endpoints. A seeded maximin permutation spreads the coupled designs;
C01 repeats the accepted combined candidate as a control. Counts 2/3/4 occur
3/4/3 times among sampled cases. This is not a guarantee of feasibility.

| Case | R (mm) | Phi (deg) | a | Chord scale | Thickness multiplier | N |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| doe1105base | 127.5 | 123 | 0 | 1 | 1 | 3 |
| doe1105c01 | 125 | 120 | 0.1 | 1.02 | 1.02 | 3 |
| doe1105c02 | 121.111 | 150 | 0.0444444 | 0.844444 | 1.11111 | 4 |
| doe1105c03 | 116.667 | 130 | 0.311111 | 0.933333 | 0.8 | 2 |
| doe1105c04 | 118.889 | 103.333 | -0.311111 | 1.15556 | 0.844444 | 3 |
| doe1105c05 | 110 | 136.667 | -0.0444444 | 1.11111 | 0.888889 | 3 |
| doe1105c06 | 112.222 | 123.333 | -0.222222 | 0.8 | 0.933333 | 3 |
| doe1105c07 | 123.333 | 96.6667 | 0.222222 | 1.2 | 1.2 | 2 |
| doe1105c08 | 114.444 | 143.333 | -0.133333 | 1.06667 | 1.15556 | 2 |
| doe1105c09 | 127.778 | 90 | 0.4 | 0.888889 | 1.06667 | 4 |
| doe1105c10 | 130 | 110 | -0.4 | 0.977778 | 0.977778 | 4 |

Input definitions are in `designs/helical_sweep_20261105/`; `manifest.json` records
the seed, sampling method and requested stages. Fresh native builds run serially
in SOLIDWORKS. Only passing candidates progress through radius, replication,
support and coverage gates. Rejections and partial builds are retained, not
replaced with better-looking designs. The baseline additionally receives the
strict sampled blade reproduction comparison. Default-parameter supports are
regenerated and trimmed, so they are not claimed to reproduce the original
penetrating support joints. No CFD or physical performance evaluation is included.

## Completed evaluation

See [EVALUATION.md](EVALUATION.md) for all eleven outcomes and native CAD links,
[results.csv](results.csv) for machine-readable values, and
[overview.png](overview.png) for input coverage and gate results. Six cases pass
the entire geometric pipeline: baseline, C01, C02, C08, C09 and C10. C03-C06
fail native guided-loft construction; C07 is a valid blade outside the fixed
envelope. Every rejected case is retained as evidence. These are coupled
experiments, not a certification of every point within the input ranges.
