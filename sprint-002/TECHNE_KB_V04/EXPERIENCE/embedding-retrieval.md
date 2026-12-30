# Embedding retrieval: decided by how the question is worded
When to load: finding entries in this knowledge base, choosing between word search and embeddings.
Standing: locally exercised; same corpus, relevance labels and metrics as the v0.3 pilot.
Confidence: high for the recorded computation; 20 queries per set, one author per set, partial labels.
Last_verified: 2026-12-30.
Disposition: qualifies the v0.3 pilot, which compared two kinds of word search only.
Corrective: yes.

41 cards. The original queries were written by the cards' author and share their vocabulary. A second set asks for the same 20 things in everyday words; it was written, and the design hashed, before any score was computed.

| Recall@5 | Original queries | Everyday wording |
|---|---:|---:|
| word search (BM25) | 72.5% | 25.8% |
| embeddings, one vector per card | 70.0% | **59.2%** |
| embeddings, best paragraph | 62.5% | 58.3% |
| both, rank fusion | 73.3% | 48.3% |

- With the cards' own terms, embeddings add nothing: the difference is −2.5 points (95% interval −14 to +10).
- In everyday words they find more than twice as much: +33 points (+22 to +46).
- Fusion helped in neither case; on everyday words the weak word ranking pulled the good one down.
- "No entry on this" is recognizable only in the cards' own terms. There the top score told all real questions from the six no-record ones; on everyday words it did so 77% of the time at best, where guessing gives 50%.

**Action.** Search by exact terms first. If the question is in everyday words, rewrite it in the vocabulary of [INDEX](../INDEX.md) or use embeddings. Judge "nothing found" by reading, not by score. When writing a card, put everyday words into "When to load".

Evidence: [design](../EXAMPLES/embedding-retrieval/DESIGN.md), [results](../EXAMPLES/embedding-retrieval/results.txt), [tests](../EXAMPLES/embedding-retrieval/tests.txt).
Related: [Retrieval pilot](retrieval-pilot.md), [retrieval evaluation](../KNOWLEDGE/retrieval-evaluation.md), [context packet](../PATTERNS/context-packet.md).
