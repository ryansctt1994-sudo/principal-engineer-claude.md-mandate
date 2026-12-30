# Typed links
When to load: explore related principles.

- [KNOWLEDGE/numerical-stability.md](../KNOWLEDGE/numerical-stability.md) **complements** [KNOWLEDGE/linear-algebra.md](../KNOWLEDGE/linear-algebra.md) — conditioning and representations.
- [SKILLS/streaming-statistics/SKILL.md](../SKILLS/streaming-statistics/SKILL.md) **requires** [KNOWLEDGE/numerical-stability.md](../KNOWLEDGE/numerical-stability.md) — floating point assumptions.
- [SKILLS/sequential-recovery/SKILL.md](../SKILLS/sequential-recovery/SKILL.md) **complements** [SKILLS/streaming-statistics/SKILL.md](../SKILLS/streaming-statistics/SKILL.md) — calibration and summaries.
- [KNOWLEDGE/identifiability.md](../KNOWLEDGE/identifiability.md) **requires** [KNOWLEDGE/probability.md](../KNOWLEDGE/probability.md) — observation likelihoods.
- [SKILLS/decision-value/SKILL.md](../SKILLS/decision-value/SKILL.md) **generalizes** [KNOWLEDGE/identifiability.md](../KNOWLEDGE/identifiability.md) — from distinction to decisions.
- [SKILLS/engineering-verification/SKILL.md](../SKILLS/engineering-verification/SKILL.md) **requires** [PATTERNS/oracles.md](../PATTERNS/oracles.md) — scope of correctness.
- [EXPERIENCE/testing.md](../EXPERIENCE/testing.md) **complements** [PATTERNS/candidate-comparison.md](../PATTERNS/candidate-comparison.md) — saturation and confounding caution.
- [EXPERIENCE/decision.md](../EXPERIENCE/decision.md) **qualifies** [EXPERIENCE/recovery.md](../EXPERIENCE/recovery.md) — only the tentative interpretation of reference dose saturation; original result remains.
- [FRONTIER/concept-reuse.md](../FRONTIER/concept-reuse.md) **complements** [PATTERNS/selective-memory.md](../PATTERNS/selective-memory.md) — abstract lessons versus raw episodes.
- [FRONTIER/procedural-memory.md](../FRONTIER/procedural-memory.md) **complements** [SKILLS/engineering-verification/SKILL.md](../SKILLS/engineering-verification/SKILL.md) — revise procedures using actual outcomes.

## v0.2 cross-disciplinary links
- [Algorithmic paradigms](../KNOWLEDGE/algorithmic-paradigms.md) **complements** [Linear algebra](../KNOWLEDGE/linear-algebra.md) — choose a representation exposing structure, rather than applying a familiar method blindly.
- [Algorithm selection](../SKILLS/algorithm-selection/SKILL.md) **requires** [Contracts](../KNOWLEDGE/contracts-and-invariants.md) — objective, legal inputs and observable output.
- [Weighted scheduling experience](../EXPERIENCE/weighted-scheduling.md) **complements** [Counterexample reasoning](../PATTERNS/counterexample-reasoning.md) — changing objective invalidates an unweighted greedy transfer.
- [Graph algorithms](../KNOWLEDGE/graph-algorithms.md) **complements** [Oracles](../PATTERNS/oracles.md) — traversal vs closure and scope of witness.
- [Systematic debugging](../SKILLS/systematic-debugging/SKILL.md) **complements** [Identifiability](../KNOWLEDGE/identifiability.md) — not all hypotheses can be distinguished by given observations.
- [Hypothesis debugging](../PATTERNS/hypothesis-debugging.md) **complements** [Decision value](../KNOWLEDGE/decision-value.md) — choose a check that can change the next action.
- [Failure reduction](../EXPERIENCE/failure-reduction.md) **complements** [Engineering verification](../SKILLS/engineering-verification/SKILL.md) — convert observed failure into concise regression.
- [Behavior-preserving change](../PATTERNS/behavior-preserving-change.md) **requires** [Contracts](../KNOWLEDGE/contracts-and-invariants.md) — distinguish refactor from intentional behavior change.
- [Context-grounded reasoning](../SKILLS/context-grounded-reasoning/SKILL.md) **requires** [Retrieval evaluation](../KNOWLEDGE/retrieval-evaluation.md) — finding records is distinct from grounding conclusions.
- [Context packet](../PATTERNS/context-packet.md) **complements** [Selective memory](../PATTERNS/selective-memory.md) — compact task-specific context, retrieve original evidence when needed.
- [Context packet](../PATTERNS/context-packet.md) **complements** [Decision value](../KNOWLEDGE/decision-value.md) — more retrieved text is useful only if it supports the decision; cost of retrieval matters.
- [Feedback-grounded refinement](../FRONTIER/feedback-grounded-refinement.md) **complements** [Engineering verification](../SKILLS/engineering-verification/SKILL.md) — self-critique suggests changes; independent checks adjudicate observable correctness.
- [Feedback-grounded refinement](../FRONTIER/feedback-grounded-refinement.md) **complements** [Procedural memory](../FRONTIER/procedural-memory.md) — feedback-conditioned retained lessons rather than unsupported self-confidence.

## v0.3 links
- [Invariant checking](../SKILLS/invariant-checking/SKILL.md) **requires** [Contracts](../KNOWLEDGE/contracts-and-invariants.md) — explicit initialization, actions and abstraction relation.
- [Finite queue experience](../EXPERIENCE/finite-queue.md) **complements** [Testing experience](../EXPERIENCE/testing.md) — state closure and test-horizon limitations.
- [Symbolic verification](../SKILLS/symbolic-verification/SKILL.md) **requires** [Symbolic equivalence](../KNOWLEDGE/symbolic-equivalence.md) — domain and normal form.
- [Symbolic equivalence](../KNOWLEDGE/symbolic-equivalence.md) **complements** [Numerical stability](../KNOWLEDGE/numerical-stability.md) — exact equality is not equal floating-point accuracy.
- [Mathematical discovery](../KNOWLEDGE/mathematical-discovery.md) **complements** [Concept reuse](../FRONTIER/concept-reuse.md) — reuse interpolation and exact proof, not a memory efficacy result.
- [Model criticism](../PATTERNS/model-criticism.md) **generalizes** [Counterexample reasoning](../PATTERNS/counterexample-reasoning.md) — falsifiable scientific scope, evidence and nuisance assumptions.
- [Model criticism](../PATTERNS/model-criticism.md) **complements** [Recovery experience](../EXPERIENCE/recovery.md) — observational aliasing and constructive reference interventions.
- [Module boundaries](../KNOWLEDGE/module-boundaries.md) **requires** [Contracts](../KNOWLEDGE/contracts-and-invariants.md) — behavior and representation independence.
- [Retrieval pilot](../EXPERIENCE/retrieval-pilot.md) **complements** [Retrieval evaluation](../KNOWLEDGE/retrieval-evaluation.md) — negative result for naïve fusion; separate no-record return.
- [Frontier review](../FRONTIER/REVIEW-v0.3.md) **complements** [Feedback refinement](../FRONTIER/feedback-grounded-refinement.md) — draft trial is not an execution.

## v0.4 links
- [Durable state](../SKILLS/durable-state/SKILL.md) **requires** [Persistent storage](../KNOWLEDGE/persistent-storage.md) — what a sync does and does not promise.
- [Database transactions](../KNOWLEDGE/database-transactions.md) **requires** [Persistent storage](../KNOWLEDGE/persistent-storage.md) — the default journal mode fails exactly where a name is not synced.
- [Durable append](../PATTERNS/durable-append.md) **requires** [Concurrency control](../KNOWLEDGE/concurrency-control.md) — repair only under the writers' lock.
- [Durability repairs](../EXPERIENCE/durability-repairs.md) **qualifies** [Behavior-preserving change](../PATTERNS/behavior-preserving-change.md) — the smallest coherent fix can still be incomplete; look for siblings.
- [Distributed fundamentals](../KNOWLEDGE/distributed-fundamentals.md) **generalizes** [Durable append](../PATTERNS/durable-append.md) — a crash after saving and a lost reply need the same key.
- [Storage structures](../KNOWLEDGE/storage-structures.md) **complements** [Algorithm selection](../SKILLS/algorithm-selection/SKILL.md) — workload first, structure second.
- [Profile first](../EXPERIENCE/profile-first.md) **complements** [Cost model](../PATTERNS/cost-model.md) — the expensive part was not the suspected one.
- [Tamper evidence](../KNOWLEDGE/tamper-evidence.md) **requires** [No silent downgrade](../PATTERNS/no-silent-downgrade.md) — a missing anchor or policy must not pass.
- [Crash-state enumeration](../PATTERNS/crash-state-enumeration.md) **complements** [Model checking](../KNOWLEDGE/invariants-and-model-checking.md) — exhaustive over a disk model instead of program states.
- [Test the test](../PATTERNS/test-the-test.md) **generalizes** [Oracles](../PATTERNS/oracles.md) — the harness needs an oracle too.
- [Held-out evaluation](../PATTERNS/held-out-evaluation.md) **complements** [Testing experience](../EXPERIENCE/testing.md) — saturation and author blind spots are two ways a score says little.
- [Claim comparison](../KNOWLEDGE/claim-comparison.md) **complements** [Model criticism](../PATTERNS/model-criticism.md) — same question and setting before calling two results a contradiction.
- [Embedding retrieval](../EXPERIENCE/embedding-retrieval.md) **qualifies** [Retrieval pilot](../EXPERIENCE/retrieval-pilot.md) — the lexical baseline holds for queries that share the cards' vocabulary, not for everyday wording.
- [Claim alignment](../EXPERIENCE/claim-alignment.md) **complements** [Context and correction](../FRONTIER/context-and-correction.md) — abstention tried on typed claims.
