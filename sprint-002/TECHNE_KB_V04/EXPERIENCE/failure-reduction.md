# Debugging: preserve the failure, shrink the input
When to load: debugging, regression tests, minimization of reproducible incorrect output.
Confidence: high for toy example; general approach source-supported, not measured debugging efficacy.
Last_verified: 2026-12-30, local example tests.
Disposition: retain method and failure trigger; no general debugging tool installed.
Corrective: yes.

**Attempt:** A toy total function sums the distinct elements of a positive-integer sequence by mistake. The contract requires summing all occurrences. Failure predicate is specifically undercounting on valid positive-integer inputs, rather than just any exception.

**Observed:** Contiguous chunk-deletion reduction took [4,1,4,2,7,7,3] to [7,7] in nine predicate checks including minimality checks. Observed total 7; expected 14. The result retains the same failure and neither single deletion does. A small-domain test exercised all 348 failure-inducing sequences of lengths 1–5 over {1,2,3}; every reduced sequence retained the undercount and had length two. Four unit tests passed, including rejection of passing or invalid inputs.

**Correction / action:** Preserve a specific failure signature while shrinking. Use the reduced input as a regression test; the toy fix is summing the full sequence. In real debugging, a smaller reproduction is evidence, not proof of causal mechanism; validate the hypothesized fix against the original and nearby cases. Single-element minimality may not imply global minimum when failures are nonmonotone or structured. No claim of automated diagnosis.

Source: [Zeller & Hildebrandt](https://www.st.cs.uni-saarland.de/publications/details/zeller-tse-2002/).
Evidence: [example](../EXAMPLES/failure-reduction/duplicate_sum.py), [recorded results](../EXAMPLES/failure-reduction/results.txt), [tests](../EXAMPLES/failure-reduction/tests.txt).
Related: [Hypothesis debugging](../PATTERNS/hypothesis-debugging.md), [Systematic debugging](../SKILLS/systematic-debugging/SKILL.md), [Counterexample reasoning](../PATTERNS/counterexample-reasoning.md).
