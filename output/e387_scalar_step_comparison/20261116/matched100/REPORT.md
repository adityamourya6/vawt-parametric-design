# Original execution attempt: incomplete control retained

This folder preserves the original factor-1/factor-2 trial and its requested 900-second execution budgets. The control returned a timeout after 88 finite history records, with no recorded inner-target misses. It is explicitly marked failed and has no completed 100-update endpoint. Its measured wrapper return time was 1,453.79 seconds, exceeding the requested polling budget; no host/scheduling cause is established here and timings are not treated as controlled performance evidence.

The factor-2 candidate completed all 100 updates, with finite/sign endpoint checks and every recorded inner target passing. No full 100-versus-100 comparison is inferred from the incomplete control in this folder. All failure records, input states, histories and logs remain intact; no numerical failure was rerun merely to obtain a favorable outcome.

The [recovered comparison](../recovered100/REPORT.md) reruns only the timed-out control, from identical input-state and case bytes, with a larger operational budget. Its first 88 numeric records reproduce this control exactly. The completed candidate is reused by verified file hashes. The revision changes no CFD settings, no iteration target and no physical/polar gate.
