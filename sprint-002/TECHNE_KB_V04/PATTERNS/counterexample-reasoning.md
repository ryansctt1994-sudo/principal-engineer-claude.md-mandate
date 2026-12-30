# Model criticism by counterexample and discriminating evidence
When to load: a plausible but unproven algorithm, apparently contradictory results, overconfident reasoning.
Standing: practical cross-domain synthesis of testing, identifiability and debugging.

Separate universal claims, bounded claims and statistical tendencies. A single valid counterexample defeats a universal claim but not necessarily a useful scoped tendency. Seek input that violates assumptions, ambiguous observables, boundary conditions or a different representation. If a necessary check passes, ask whether a competing incorrect solution could also pass.

Before more testing, ask: if this observation were produced, which explanation or action would change? Prefer tests distinguishing competing hypotheses, not just confirming what both predict. When no available observation distinguishes them, state the limitation and seek new information if worthwhile. Preserve the old counterexample after correcting the hypothesis so future work does not rediscover the same mistake.

Illustrations: weighted scheduling invalidates a greedy transfer assumption; paired inversion/bias traces invalidate causal inference from the shared audit history; saturation of mutant detection limits comparative evaluation.

Related: [Testing experience](../EXPERIENCE/testing.md), [Recovery experience](../EXPERIENCE/recovery.md), [Weighted scheduling](../EXPERIENCE/weighted-scheduling.md), [Decision value](../KNOWLEDGE/decision-value.md).

For scientific claims use the [model-criticism checklist](model-criticism.md), including observation map, parameter ranges and prospective falsifiers.
