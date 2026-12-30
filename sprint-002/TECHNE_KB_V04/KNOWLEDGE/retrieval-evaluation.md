# Retrieval quality and decision-grounded context
When to load: knowledge search, retrieval-augmented generation, context selection, stale or conflicting records.
Standing: established retrieval concepts and research-supported cautions; local diagnostics added v0.3 and v0.4; no independent retrieval benchmark.

Retrieval has multiple stages: find candidate records, rank/filter them for relevance, inspect evidence, then synthesize. Each can fail independently. Lexical search is useful for exact filenames, errors, version identifiers and technical terms. Semantic retrieval may find paraphrases but can be weaker at exact symbolic constraints. Source provenance, version and applicability are independent of similarity.

If ranked lists must be combined, reciprocal rank fusion uses a score sum over lists of 1/(k + rank), where ranks start at 1, absent entries contribute zero, and k is positive. Deduplicate within lists and use a stable tie rule. This combines ranking positions, not confidence that a claim is true. BEIR research reports that a lexical BM25 baseline performs robustly across its tasks, with more expensive methods sometimes improving ranking; do not generalize that ranking to our corpus without testing.

Evaluate retrieval separately from answer generation:
- Recall@k = fraction of relevant records retrieved among the first k, for queries with known relevant records.
- Precision@k = fraction of retrieved slots that are relevant (define treatment of short result lists).
- Reciprocal rank = reciprocal position of first relevant result, zero if none. Use mean across queries when appropriate.
- No-record controls: report false matches/false assertions; recall is undefined on queries with no relevant records.
- Answer quality: inspect actual supporting passages, source versions, contradicting passages and correct abstention. High retrieval recall alone is insufficient.

Context research: Liu et al. observed sensitivity to evidence position in their long-context tasks. This supports testing packing and selective retrieval, not assuming all current models always exhibit a fixed positional effect.

Sources: [BEIR](https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/hash/65b9eea6e1cc6bb9f0cd2a47751a186f-Abstract-round2.html), [RRF paper](https://cormack.uwaterloo.ca/cormack/cormacksigir09-rrf.pdf), [Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/).
Related: [Context packet](../PATTERNS/context-packet.md), [context skill](../SKILLS/context-grounded-reasoning/SKILL.md), [selective memory](../PATTERNS/selective-memory.md).

Local counterexample to indiscriminate rank fusion: [same-author v0.2 card retrieval diagnostic](../EXPERIENCE/retrieval-pilot.md). It compares two lexical views, not semantic embeddings. Treat no-record return separately from no-answer generation.

v0.4: [embeddings tested on the same corpus](../EXPERIENCE/embedding-retrieval.md). With the cards' own terms they match word search; with everyday wording they find 59% against 26%. So the wording of test queries decides the winner: test with questions written by, or for, people who do not know the documents. Embedding model: sentence embeddings compared by cosine ([Reimers and Gurevych, 2019](https://aclanthology.org/D19-1410/)).
