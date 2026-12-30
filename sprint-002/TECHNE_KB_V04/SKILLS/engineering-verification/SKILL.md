---
name: engineering-verification
description: "Design useful tests and evaluate engineering changes; use for new algorithms, debugging, refactoring or model comparisons."
metadata:
  status: working-local-recipe
  evidence: R001/R002-P01 synthetic tasks; steps 6 and 7 from sprint 002
---
# Engineering verification
Activation: a proposed behavior or change with an observable contract.
1. Define inputs, outputs, invalid cases, and acceptance criteria before measuring when feasible.
2. Choose a simple baseline and independently expressed oracle or partial checks; test empty, boundary and stateful cases.
3. Run equal evaluation budgets when comparing methods. Check correct controls and retain counterexamples.
4. Score distinct defects, wrong outputs, costs and coverage separately; avoid treating repeated cases as independent.
5. If endpoint saturates, mark inconclusive; design a more sensitive future task without retroactively moving gates.
6. Where inputs can be generated, compare with a small second implementation. Show that the test can fail: run it on known-bad and on unchanged code ([test the test](../../PATTERNS/test-the-test.md)).
7. Before a release, provoke every error a caller can meet: wrong type, missing or foreign file, full disk, lock held elsewhere, oversized input. In sprint 002 this found 13 faults in four packages whose tests all passed.
8. If uncertainty remains, report scope and request sealed external review when general transfer is the question.
Termination: contract checked in scoped tests, limitations and unresolved cases retained.
Failure modes: contaminated evaluation, incomplete oracle, mismatched resources, misleading proxy metrics.
Evidence: [Testing experience](../../EXPERIENCE/testing.md), [claim alignment](../../EXPERIENCE/claim-alignment.md).
