# Inner-iteration choice (amendment A, rule 2), recorded before the production run

**Test:** 3 time steps at 2° per step (tip speed ratio 1.46), 15 inner iterations, following 5 start-up steps at 1°.

**Continuity residual within each step** (from the Fluent transcript):

| Step | First iterations | After 10 | After 15 |
| --- | --- | --- | --- |
| 1 | 0.212 | 0.0057 | 0.0008 |
| 2 | 0.094 (peak) | 0.0067 | 0.0008 |
| 3 | 0.068 | 0.0061 | 0.00085 |

- **Rule:** the smallest of {5, 8, 10, 15} with a ≥ 2-order drop. At 10 iterations the drop is about 1.6 orders, so the rule selects **15**.
- **Cost:** 160 s for 3 steps, i.e. **53 s per step**, about 2.7 h per revolution on 4 processes.
