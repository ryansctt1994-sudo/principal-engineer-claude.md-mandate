# Invariant checking and finite models
When to load: state machines, queues, workflows, finite protocols, bugs requiring operation histories.
Standing: established principle; locally exercised in a bounded sequential queue.

An invariant is a predicate true in the initial state and preserved by all allowed transitions. A model checker explores reachable states under a precise initial condition and transition relation. For a finite model, closure under the transition relation plus a checked invariant establishes safety for that model. BFS with predecessor traces identifies shortest counterexamples in number of transitions. State merging is sound only if the retained state captures every future-relevant dependency.

| Method | Best role | Limit |
|---|---|---|
| Unit tests | Specific behaviors, examples, regressions | Sparse histories |
| Generated random traces | Find unexpected histories cheaply | Cannot claim exhaustive coverage |
| Finite explicit-state exploration | Exhaust retained reachable state space and transition checks | State explosion; model assumptions determine scope |
| Inductive proof | Generalize across unbounded cases when theorem and preservation proved | Proof may model wrong behavior |

For implementation comparison, define an abstract reference transition and check returned outputs plus the concrete representation relation at each step. Record exact capacity, data alphabet, permitted actions, and whether concurrency, faults and liveness are modeled. An invariant that holds for all states visited by one bounded search does not certify arbitrary implementations or liveness.

Source: [Lamport TLA+ overview](https://lamport.org/tla/high-level-view.html), [TLA+ tools](https://lamport.org/tla/tools.html). The teaching checker is a Python BFS, not TLC or a TLA+ proof.
Related: [Contracts](contracts-and-invariants.md), [queue example](../EXPERIENCE/finite-queue.md), [invariant checking](../SKILLS/invariant-checking/SKILL.md).
