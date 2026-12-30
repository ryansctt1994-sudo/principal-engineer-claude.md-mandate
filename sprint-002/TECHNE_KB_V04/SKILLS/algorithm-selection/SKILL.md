---
name: algorithm-selection
description: "Select and justify an algorithm or data structure for a new problem; use for performance, scheduling, graph, sequence or combinatorial tasks."
metadata:
  status: locally-exercised-example
  evidence: weighted-interval-scheduling finite example
---
# Algorithm selection
Activation: functional objective is known but implementation or computational strategy is uncertain.
1. Define exact problem, constraints, input domain, resource targets and acceptable approximation.
2. Write a simple direct or exhaustive baseline. Identify candidate reductions: ordering, reusable state, separability, graph structure, monotonicity, symmetry, aggregation.
3. Pick a small set of alternatives; explicitly state each precondition and worst/expected cost. Do not reuse a greedy rule from a different objective without proof.
4. Explain why the chosen representation preserves essential information. Test against a separately expressed oracle on small inputs and counterexamples on dangerous boundaries.
5. Compare performance only if it matters; distinguish operation count from elapsed time. Keep simplest sufficient method.
Failure/recovery: if a proof or oracle finds a contradiction, reduce the failing family; revise state, objective or algorithm rather than weakening the requirement. If finite enumeration grows too fast, scale down the oracle while preserving semantics.
Termination: chosen approach has explicit scope, rationale, verification and trade-offs; remaining gaps labeled.
For storage and indexes start from [storage structures](../../KNOWLEDGE/storage-structures.md); before replacing anything for speed, [profile first](../../EXPERIENCE/profile-first.md).
References: [paradigms](../../KNOWLEDGE/algorithmic-paradigms.md), [graphs](../../KNOWLEDGE/graph-algorithms.md), [worked experience](../../EXPERIENCE/weighted-scheduling.md), [verification](../engineering-verification/SKILL.md).
