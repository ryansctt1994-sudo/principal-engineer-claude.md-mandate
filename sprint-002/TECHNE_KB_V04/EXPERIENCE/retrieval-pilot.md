# Retrieval: a negative result for indiscriminate fusion
Scope caveat: token-overlap gating is a simple lexical heuristic, not grounding or a reliable no-answer detector.
When to load: retrieving TECHNE entries, evaluating relevance and no-record behavior, deciding whether to add semantic complexity.
Standing: locally exercised; descriptive same-author diagnostic.
Confidence: high for frozen computation; limited generalizability due to partial curated labels and deliberate same-corpus queries.
Last_verified: 2026-12-30.
Disposition: retain lexical baseline; do not promote two-view fusion as a general improvement.
Corrective: yes.

41 exact v0.2 cards frozen before scoring; 20 positive queries with hand-labeled relevant cards and 6 no-record queries. BM25-style lexical ranking compared with RRF of full-text lexical ranks plus header-character-trigram ranks. Both are lexical views, not an embedding retrieval comparison.

| Metric | Lexical | Fused |
|---|---:|---:|
| Macro recall@5 | 72.50% | 66.67% |
| MRR@5 | .9250 | .9125 |
| Hit@5 | 20/20 | 20/20 |
| Gated recall@5 | 72.50% | 65.00% |
| No-record queries with any return | 6/6 | 6/6 |
| No-record false returns after token-overlap gate | 5/6 | 2/6 |

Fusion lost ranking recall while producing fewer gated false returns, and no control achieved reliable no-answer behavior. The gate is deliberately simple and not answer grounding. These are false retrieval returns, not false generated answers, and qrels may omit relevant entries. No reweighting or threshold tuning after seeing results. Prefer exact identifiers and simple lexical matching as a starting point; inspect source before asserting; separately evaluate true semantic/hybrid retrieval and no-answer performance if warranted.

Evidence: [frozen design](../EXAMPLES/retrieval-check/DESIGN.md), [queries](../EXAMPLES/retrieval-check/queries.json), [results](../EXAMPLES/retrieval-check/results.json), [five unit tests](../EXAMPLES/retrieval-check/tests.txt). The corpus zip is a frozen evaluation snapshot, not new active memory.
v0.4 follow-up: [embedding retrieval](embedding-retrieval.md) used the same corpus and labels. The lexical baseline holds for these queries, which share the cards' vocabulary, and falls behind when the same questions are asked in everyday words.
Related: [Retrieval evaluation](../KNOWLEDGE/retrieval-evaluation.md), [Context skill](../SKILLS/context-grounded-reasoning/SKILL.md).
