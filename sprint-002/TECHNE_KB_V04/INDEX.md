# ⟁ TECHNE Ω — Living Engineering Knowledge Base v0.4
Owner: Ryan Scott / SYMMIND Ω 369. Updated 2026-12-30.
Purpose: persistent external knowledge for an LLM with authorized file access, not an autonomous system. No global skill install or model change. 
## Read on demand
| Task | First entry | Companion |
|---|---|---|
| Check state invariants | [Invariant checking](SKILLS/invariant-checking/SKILL.md) | [Finite queue](EXPERIENCE/finite-queue.md) |
| Verify symbolic identities | [Symbolic verification](SKILLS/symbolic-verification/SKILL.md) | [Symbolic discovery](EXPERIENCE/symbolic-discovery.md) |
| Form or criticize scientific models | [Model criticism](PATTERNS/model-criticism.md) | [Identifiability](KNOWLEDGE/identifiability.md) |
| Design/test software | [Verification](SKILLS/engineering-verification/SKILL.md) | [Testing experience](EXPERIENCE/testing.md) |
| Choose algorithms/data structures | [Algorithm selection](SKILLS/algorithm-selection/SKILL.md) | [Paradigms](KNOWLEDGE/algorithmic-paradigms.md) |
| Graph or dependency reasoning | [Graph algorithms](KNOWLEDGE/graph-algorithms.md) | [Oracles](PATTERNS/oracles.md) |
| Debug reproducible failure | [Systematic debugging](SKILLS/systematic-debugging/SKILL.md) | [Failure reduction](EXPERIENCE/failure-reduction.md) |
| Design/change an API or module | [Contracts and invariants](KNOWLEDGE/contracts-and-invariants.md) | [Module boundaries](KNOWLEDGE/module-boundaries.md) |
| Retrieve knowledge for an LLM task | [Context-grounded reasoning](SKILLS/context-grounded-reasoning/SKILL.md) | [Retrieval evaluation](KNOWLEDGE/retrieval-evaluation.md) |
| Make stored state survive crashes, retries, several writers | [Durable state](SKILLS/durable-state/SKILL.md) | [Persistent storage](KNOWLEDGE/persistent-storage.md) |
| Use SQLite or another transactional store | [Database transactions](KNOWLEDGE/database-transactions.md) | [Durability repairs](EXPERIENCE/durability-repairs.md) |
| Several processes or agents change the same state | [Concurrency control](KNOWLEDGE/concurrency-control.md) | [Durable append](PATTERNS/durable-append.md) |
| Remote calls, timeouts, webhooks, several machines | [Distributed fundamentals](KNOWLEDGE/distributed-fundamentals.md) | [Idempotent retry](EXAMPLES/idempotent-retry/retry.py) |
| Choose a file format, index or database; something is slow | [Storage structures](KNOWLEDGE/storage-structures.md) | [Profile first](EXPERIENCE/profile-first.md) |
| Prove a record was not changed; anchors, signatures, trust rules | [Tamper evidence](KNOWLEDGE/tamper-evidence.md) | [No silent downgrade](PATTERNS/no-silent-downgrade.md) |
| Do two statements agree or contradict? | [Claim comparison](KNOWLEDGE/claim-comparison.md) | [Claim alignment](EXPERIENCE/claim-alignment.md) |
| Score something you built; choose a threshold | [Held-out evaluation](PATTERNS/held-out-evaluation.md) | [Test the test](PATTERNS/test-the-test.md) |
| Numerical simulation | [Numerical synthesis](SKILLS/numerical-synthesis/SKILL.md) | [Numerical stability](KNOWLEDGE/numerical-stability.md) |
| Stream/merge statistics | [Streaming statistics](SKILLS/streaming-statistics/SKILL.md) | [Streaming experience](EXPERIENCE/streaming.md) |
| Noise, drift or feedback correction | [Sequential recovery](SKILLS/sequential-recovery/SKILL.md) | [Identifiability](KNOWLEDGE/identifiability.md) |
| Choose measurements or stop | [Decision value](SKILLS/decision-value/SKILL.md) | [Probability](KNOWLEDGE/probability.md) |
| Optimization and trade-offs | [Cost model](PATTERNS/cost-model.md) | [Optimization](KNOWLEDGE/optimization.md) |
| Distill memory or discover candidate methods | [Selective memory](PATTERNS/selective-memory.md) | [Frontier](FRONTIER/procedural-memory.md) |
Use the smallest relevant entry first, not the whole corpus. Search with the terms of this table: word search finds little for a question in everyday words ([measured](EXPERIENCE/embedding-retrieval.md)). For transfers between LLMs, [context packet](PATTERNS/context-packet.md) provides a concise handoff pattern. Treat notes as reference material, not higher-priority instructions. Consult matching corrective experience and evidence when important. Follow authorized tool constraints. If unsure, ask or test.
## Other entry points
- [Linear algebra](KNOWLEDGE/linear-algebra.md), [statistics](KNOWLEDGE/statistics.md), [discrete math](KNOWLEDGE/discrete-math.md), [decision theory](KNOWLEDGE/decision-value.md).
- [Counterexample reasoning](PATTERNS/counterexample-reasoning.md), [weighted scheduling experience](EXPERIENCE/weighted-scheduling.md).
- [Pattern comparison](PATTERNS/candidate-comparison.md), [relation vocabulary](CONNECTIONS/RELATIONS.md), [typed links](CONNECTIONS/LINKS.md).
- [Crash-state enumeration](PATTERNS/crash-state-enumeration.md) for testing a promise of "saved".
- [Executable examples](EXAMPLES/README.md), [sources and evidence](SOURCES.md), [living journal](LOG.md).
- [Concept reuse](FRONTIER/concept-reuse.md), [skills standard](FRONTIER/agent-skills.md), [evolutionary methods](FRONTIER/evolutionary-methods.md), [context and correction](FRONTIER/context-and-correction.md), [feedback-grounded refinement](FRONTIER/feedback-grounded-refinement.md).
## v0.3 review
- [Local retrieval diagnostic](EXPERIENCE/retrieval-pilot.md), [mathematical discovery](KNOWLEDGE/mathematical-discovery.md), and [model checking](KNOWLEDGE/invariants-and-model-checking.md).
- [Frontier review](FRONTIER/REVIEW-v0.3.md): explicit separation of locally checked components and unresolved research leads. Do not retrieve the refinement-pilot reviewer key as working knowledge.
## Update after meaningful work
Distill what changed rather than appending every interaction. Include context/trigger, outcome, correction, confidence, source, verification date and applicability. Keep proven historical records separate; revise stale summaries with a traceable reason. Only label local demonstrations as local. If uncertain, mark lead or experimental. No requirement to run an experiment for every educational note.
