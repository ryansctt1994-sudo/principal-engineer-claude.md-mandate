# Decision-relative information
When to load: Choosing observations, experiments or stopping rules.
Standing: established principle / educational synthesis (not a new local discovery).

**Principle:** For prior p and action loss L, Bayes risk R(p)=min_a E_p[L(H,a)]. EVSI=R(p) minus expected posterior Bayes risk; subtract acquisition cost for net value.

**Why it matters:** Different observations can change beliefs yet leave the optimal action and expected decision risk unchanged.

**Common failure:** Maximizing entropy reduction alone, treating empirical accuracy curves as EVSI, ignoring model misspecification or intervention costs.

Related: [Decision-value skill](../SKILLS/decision-value/SKILL.md), [decision experience](../EXPERIENCE/decision.md).
