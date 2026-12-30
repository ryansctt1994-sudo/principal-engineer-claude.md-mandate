# Embedding retrieval on the v0.3 pilot's frozen corpus
Fixed before any score was computed; `as_run/PRE_RUN.sha256` holds the hashes.

Question left open by the v0.3 pilot: does true semantic retrieval beat the lexical baseline on these cards?

Data: the same 41 cards, 20 queries, relevance sets and 6 no-record queries as `../retrieval-check`. The pilot's author wrote those queries knowing the cards, so they share vocabulary. A second set, `plain_queries.json`, asks for the same 20 things in everyday words, with the same relevance sets. An AI wrote it after reading the cards and before scoring anything.

Methods:
- lexical: `rank()` of `../retrieval-check/retrieval.py`, unchanged.
- embedding, card: cosine between the query and the first 256 tokens of the card. Model all-MiniLM-L6-v2.
- embedding, paragraph: highest cosine over the card's paragraphs (split at blank lines, pieces under 20 characters dropped).
- hybrid: reciprocal rank fusion (k = 60) of the lexical and paragraph rankings.

Measures: macro recall@5 (primary), MRR@5, hit@5. Recall difference from lexical with a 95% interval from a paired bootstrap over queries (10,000 draws, seed 1). For "no record": the chance that a real query's top score exceeds a no-record query's top score (0.5 is guessing).

Expected: lexical at least as good on the original queries, embeddings better on the plain ones. No tuning after scoring. One author, partial relevance labels, no answer generation.

## After the run
`as_run/` holds the files exactly as hashed before scoring, and their output. Afterwards `score.py` and `embed.py` were changed once: they had stored 850 KB of vectors rounded to five decimals and now store 34 KB of cosines, computed before rounding. Every ranking, recall, MRR, hit rate and interval stayed the same. One secondary figure moved: separation for "embedding, card" on the original queries, from 0.99 to 1.00, where rounding had flipped a near-tie.
