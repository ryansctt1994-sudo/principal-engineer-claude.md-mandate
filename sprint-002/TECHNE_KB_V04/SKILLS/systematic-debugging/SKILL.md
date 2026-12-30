---
name: systematic-debugging
description: "Diagnose local software errors with reproducible tests, competing hypotheses, reduced inputs and regression checks."
metadata:
  status: locally-exercised-example
  evidence: deterministic toy input reduction
---
# Systematic debugging
Activation: observed failure or mismatch within a permitted code/test environment.
1. Record expected vs actual output, exact reproduction and known passing control.
2. Map data/control flow and inspect relevant boundary state. Form plausible alternative causes and identify a test that separates them.
3. Reduce deterministic failing inputs while preserving the original failure signature. Record invalid/inconclusive inputs distinctly; use structure-aware reduction for structured input.
4. Isolate and modify the responsible mechanism; avoid unrelated refactoring.
5. Replay failing and passing controls, then broader relevant tests. Record a concise corrective lesson with source and scope.
Failure/recovery: if changes do not help, revert the trial and revise hypothesis; for flaky behavior, collect bounded repeat observations; do not label absence of reproduction as resolution. If required state, permissions or data are unavailable, report the blocker.
Termination: reproduction and regression evidence, or explicit unresolved diagnosis.
References: [Hypothesis debugging](../../PATTERNS/hypothesis-debugging.md), [Small changes](../../PATTERNS/behavior-preserving-change.md), [Counterexample reasoning](../../PATTERNS/counterexample-reasoning.md), [Local example](../../EXPERIENCE/failure-reduction.md).
