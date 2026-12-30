# Numerical stability
When to load: Floating point, simulation, large offsets, variance, convergence.
Standing: established principle / educational synthesis (not a new local discovery).

**Principle:** Distinguish mathematical model, numerical representation, algorithmic stability and input conditioning. Estimate error against a reference and preserve scale.

**Why it matters:** Cancellation and stiffness can invalidate seemingly reasonable algorithms even when outputs are finite.

**Common failure:** Using raw moments for nearly constant large values; exact arithmetic on rounded inputs cannot restore original lost precision.

Related: [Streaming statistics](../SKILLS/streaming-statistics/SKILL.md), [numerical synthesis](../SKILLS/numerical-synthesis/SKILL.md).

For a worked conjugate example with cancellation at large x, see [symbolic equivalence](symbolic-equivalence.md) and [local comparison](../EXPERIENCE/symbolic-discovery.md).
