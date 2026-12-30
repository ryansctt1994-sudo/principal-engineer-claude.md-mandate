# Testing methods and saturated evaluation
When to load: Choosing oracles, mutation testing, independent evaluation.
Confidence: High for recorded bounded outcomes; low for transfer.
Last_verified: 2026-12-30 (source evidence reviewed for this consolidation; execution date in linked archive).
Disposition: retained as distilled knowledge; original records preserved.
Corrective: yes.

**Attempt:** R001 compared illustration-driven with finite differential/model-based testing; R002-P01 crossed exact vs partial checking and input schedules.

**Observed:** R001 2/7 vs 7/7 and 1/6 vs 6/6 detection with unequal budgets; overlap in R001 A. P01 all four cells detected 160/160 at equal implementation calls; exact oracle flagged 574 wrong outputs that local properties accepted.

**Correction / action:** Do not infer method superiority from confounded detection rates or a saturated endpoint. Score output errors, budget and coverage separately. Prefer sealed paired unfamiliar tasks for transfer; no independent P02 execution yet.

**Evidence:** [R001 report](https://chatgpt.com/library?file_id=libfile_7c84129adecc8191badeffc33ad99e12&account_id=personal); [R002-P01 report](https://chatgpt.com/library?file_id=libfile_ab38af116c44819195707ce7dadc2d96&account_id=personal).

**Related:** [Verification](../SKILLS/engineering-verification/SKILL.md).
