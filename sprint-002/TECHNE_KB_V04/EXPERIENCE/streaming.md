# Shifted moments and cancellation
When to load: Variance, streaming summaries, big offsets.
Confidence: High local; no universal robustness or performance claim.
Last_verified: 2026-12-30 (source evidence reviewed for this consolidation; execution date in linked archive).
Disposition: retained as distilled knowledge; original records preserved.
Corrective: yes.

**Attempt:** Compare naive, unshifted, shifted, merged and batch references on 222 streams.

**Observed:** Naive 63/222, unshifted 100/222, shifted and merged 222/222, stdlib pvariance 222/222; naive 49 negatives.

**Correction / action:** Use stdlib batch when suitable, shifted moments when mergeability or bounded-memory streaming matters. Check exact received-float oracle and order sensitivity; reject overflow.

**Evidence:** Synthesis 004 archive, projects/streaming-stats/results.json.

**Related:** [Streaming skill](../SKILLS/streaming-statistics/SKILL.md).
