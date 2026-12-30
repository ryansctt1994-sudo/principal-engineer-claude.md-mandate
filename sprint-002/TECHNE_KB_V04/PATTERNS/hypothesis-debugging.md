# Hypothesis-driven debugging and failure reduction
When to load: a reproducible incorrect result, intermittent local test, confusing symptom, repeated unsuccessful fixes.
Standing: source-supported troubleshooting method; toy reduction example locally exercised.

1. Establish expected vs actual behavior, which input and environment reproduces the failure, and a distinguishable failure signature.
2. Compare at least two plausible causes. Predict an observation that differs between them; inspect boundary state or isolate a component with small checks.
3. Reduce failing input while preserving the same failure, not merely any exception. Use chunk deletions and smaller subdivisions, using a deterministic predicate where possible. If it is flaky or input validity is sensitive, record inconclusive outcomes separately and use repeat conditions or structure-aware reduction.
4. Change one coherent mechanism at a time, verify the original reproduction and nearby passing behavior. Restore baseline if the hypothesis fails.
5. Preserve the smallest useful reproduction and the corrected rule; don't retain all noisy intermediate guesses.

Reduction algorithms such as delta debugging can find a locally minimal failure-inducing input under defined conditions; minimal by single deletion is not globally smallest. A passing reduction does not disprove a cause if the test changes behavior or valid state. Reproducibility is not root-cause proof.

Sources: [Google SRE effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/), [Zeller & Hildebrandt, delta debugging](https://www.st.cs.uni-saarland.de/publications/details/zeller-tse-2002/).
Related: [Identifiability](../KNOWLEDGE/identifiability.md), [decision value](../KNOWLEDGE/decision-value.md), [debugging skill](../SKILLS/systematic-debugging/SKILL.md).
