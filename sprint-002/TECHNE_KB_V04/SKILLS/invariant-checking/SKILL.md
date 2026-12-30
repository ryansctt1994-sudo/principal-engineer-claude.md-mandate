---
name: invariant-checking
description: "Use finite state exploration and independently expressed transition models to examine history-sensitive logic and invariants."
metadata:
  status: locally-exercised-example
  evidence: bounded sequential ring queue
---
# Invariant checking
Activation: a finite or bounded model has a state, transition relation and safety contract.
1. Specify state, initial conditions, actions, output contracts, representation relation and reachability bounds.
2. Use deterministic exploration with state deduplication only when state captures all future-relevant information. Keep shortest counterexample via BFS where practical.
3. Check invariant initially and after each action; compare observable outputs with independent specification. Verify correct control and explicit negative control.
4. Report explored-state closure or first violation, counts, bounds, and unmodeled properties. Random tests provide a complementary spread across parameter or history ranges.
Failure: a sparse generator may miss a rare history; state abstraction may hide a bug; liveness and concurrency require different checks. If state explosion blocks closure, disclose truncation.
Termination: scoped complete check or counterexample, with reproduction and limits.
References: [Model checking](../../KNOWLEDGE/invariants-and-model-checking.md), [Queue experience](../../EXPERIENCE/finite-queue.md).
