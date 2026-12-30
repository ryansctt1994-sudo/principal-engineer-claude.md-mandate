# Recovery, ambiguity and paired inference
When to load: Noisy feedback, drift, reference measurement.
Confidence: High recorded local comparison; moderate conditional subgroup interpretation; no FLUMEN transfer.
Last_verified: 2026-12-30 (source evidence reviewed for this consolidation; execution date in linked archive).
Disposition: retained as distilled knowledge; original records preserved.
Corrective: yes.

**Attempt:** Synthesis 003 compared six estimators on 1,280 main traces plus 256 bias-control traces; its separate reference extension reused the 512 paired worlds under four modes and three methods. Synthesis 004 subsequently reconciled the accounting and performed paired inference.

**Observed:** Main clipped 90.26%, EWMA 90.18%; S004 post-hoc paired-bootstrap difference interval −0.27 to +0.44 pp. Clipping helped impulses (+6.16 pp) but had 259 vs 176 missed sustained recoveries / 2304. 256 exact alias pairs. Correct accounting: 3,538,944 base scores, 2,359,296 separate extension scores, not independent.

**Correction / action:** Keep both estimators; audit stable switches and recovery; seek a genuinely distinguishing channel, not merely more data. Treat saturated or null differences as inconclusive, not equivalence.

**Evidence:** Synthesis 003 original projects/adaptive-recovery/{recovery.py,results.json,reference_results.json}; all three byte-identical in S004. Synthesis 004 projects/decision-value/AUDIT_NOTES.md supplies the accounting and paired analysis. See [sources](../SOURCES.md).

**Related:** [Identifiability](../KNOWLEDGE/identifiability.md), [sequential recovery](../SKILLS/sequential-recovery/SKILL.md).
