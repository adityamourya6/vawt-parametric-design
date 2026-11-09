# Default/C03 supported-rotor checkpoint

Both accepted direct-G1 blades now pass their specified full rotor and regenerated support pipeline:

- Default: 3 blades, 10 valid native solids, 45 body pairs without positive-volume overlap, 12 intended contact interfaces with sampled coverage.
- C03: 2 blades, 7 valid native solids, 21 body pairs without positive-volume overlap, 8 intended contact interfaces with sampled coverage.

All rotor spacing, native contact/temporary-union, supported-envelope and two-level coverage checks pass. A total of 2,020 interface samples is retained. Read-back dimensions and solid volume are in each model's assembly_measurements.json. The total model height is 560 mm, including the preserved shaft extending below the 410 mm blade span.

- [Default supported model](../../helical_supports/g1repeat1109base/supported_g1repeat1109base.SLDPRT)
- [C03 supported model](../../helical_supports/g1repeat1109c03/supported_g1repeat1109c03.SLDPRT)
- [Stage results](results.json)
- [Reference preservation](reference_preservation.json)

The original native and inspection reference files remain byte-identical. New support joints are regenerated against the new surfaces, not reproductions of the original penetrating geometry. These are native multibody parts; contact/coverage does not establish bonded structural strength. Full-domain, CFD and physical performance are not claimed.
