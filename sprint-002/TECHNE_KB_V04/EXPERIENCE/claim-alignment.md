# Claim alignment: good scores, wrong numbers
When to load: matching claims, judging a text classifier, trusting a held-out score.
Standing: locally exercised, experimental.
Confidence: high for the recorded runs; low for transfer to other texts.
Last_verified: 2026-12-30.
Disposition: usable as a reviewer's aid; not promoted to an automatic check.
Corrective: yes.

**Attempt.** A library compares two claims by fields first (numbers with units, setting, condition, revision), then with an inference model and embeddings, and may abstain. Baselines: word overlap, embeddings alone, the inference model alone, FERRY's auditor.

**Observed**

| Test | FERRY auditor | Inference model alone | Library |
|---|---|---|---|
| 84 held-out pairs, accuracy | 25% | 42% | 82% |
| the same, false disagreement | 28% | 25% | 3% |
| 321 expert-labelled pairs, contradictions found | 1% | 73% | 25%, later 34% |
| 17 real pairs without any contradiction, alarms | 3 | 5 | 0 |
| 20,000 generated number pairs, wrong | not run | not run | 26%, later 0 |

**What went wrong**
- Rules that worked on 7-word sentences misfired on 28-word ones: some unmatched "in …" or "when …" explained 20 of 100 real contradictions away. Requiring the rest of the claims to match cut that to 7.
- "0.91" and "0.92" counted as equal. No hand-written pair, development or held-out, had tested that. A 20-line exact version, written for this knowledge base as a teaching example, exposed it by accident.

**Correction / action**
1. Test number handling with generated pairs against a second implementation, always.
2. Get outside data before writing rules, not after.
3. Let a cue explain a difference only when the rest of the claims match.
4. The two methods fail differently, so choose by the cost of a miss against the cost of a false alarm.

Evidence: Sprint 002 package `claim-alignment` 0.3.0 (data, frozen version, stored model scores).
Related: [Claim comparison](../KNOWLEDGE/claim-comparison.md), [held-out evaluation](../PATTERNS/held-out-evaluation.md), [test the test](../PATTERNS/test-the-test.md).
