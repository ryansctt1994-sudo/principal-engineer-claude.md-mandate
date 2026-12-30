# Profile first: FERRY's slow records were not a storage problem
When to load: a proposal to replace storage, language or library "for speed".
Standing: locally exercised.
Confidence: high for the ratios on one machine; absolute times do not transfer.
Last_verified: 2026-12-30.
Disposition: retained as distilled knowledge.
Corrective: yes.

**Question.** Would a SQLite store make FERRY v0.5 faster?

**Observed**, median ms per recorded file:

| | v0.5 files | SQLite store |
|---|---:|---:|
| 100 entries, signed, original Ed25519 | 531 | 566 |
| 100 entries, signed, faster Ed25519 | 7.7 | 6.5 |
| 10,000 entries, unsigned | 127 | 1.3 |

Signing took more than 99% of the time: pure-Python Ed25519 in affine coordinates, with two modular inversions per point addition. The same algorithm in extended coordinates gives identical keys and signatures and is about 70 times faster per record. At that size a new store alone would have changed nothing. At 10,000 entries the picture reverses, because v0.5 rereads the whole ledger on every append.

**Correction / action**
1. Ask where the time goes before choosing the cure.
2. Measure at today's size and at the expected one.
3. Prefer the change that keeps formats and interfaces: 64 lines against 220 for the store.
4. Check the fast version against the slow one and against a separate implementation.

Evidence: Sprint 002 `ferry-assessment` (`results_bench.*`, `test_candidates.py`).
Related: [Cost model](../PATTERNS/cost-model.md), [storage structures](../KNOWLEDGE/storage-structures.md), [candidate comparison](../PATTERNS/candidate-comparison.md).
