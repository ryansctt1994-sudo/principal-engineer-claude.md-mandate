---
name: context-grounded-reasoning
description: "Use a persistent knowledge base selectively when reasoning, reviewing research or solving engineering tasks across sessions."
metadata:
  status: documented-candidate-workflow
  evidence: source-supported guidance; no model efficacy trial
---
# Context-grounded reasoning
Activation: a task could benefit from relevant existing knowledge or prior work.
1. Identify the task, exact entities/versions, assumptions, and what evidence would change the decision. Read the index and choose a short relevant packet.
2. Retrieve the current source and relevant corrective experience; distinguish actual evidence from untested advice. Prefer authoritative or exact references when needed.
3. Check applicability: are the target conditions, task contract and observation map comparable? A similar term does not mean same mechanism.
4. Reason or implement using only needed context. If key evidence is missing, seek it; if contradictions remain, report them and bound the conclusion.
5. After meaningful use, update the existing card or add a narrowly reusable insight. Preserve provenance, negative outcomes and previous raw evidence. Resist duplicate notes.
Failure/recovery: [self-critique is not independent verification](../../FRONTIER/feedback-grounded-refinement.md); avoid forcing retrieved advice onto mismatched tasks; inspect source rather than repeating summaries; when no record supports an assertion, abstain or mark it as a hypothesis.
Termination: requested result with bounded claim and evidence, plus only justified knowledge changes.
References: [Context packet](../../PATTERNS/context-packet.md), [Retrieval evaluation](../../KNOWLEDGE/retrieval-evaluation.md), [Selective memory](../../PATTERNS/selective-memory.md).

Local retrieval diagnostics: [retrieval experience](../../EXPERIENCE/retrieval-pilot.md); simple lexical ranking outperformed two-view RRF on the fixed small query set. [Embedding retrieval](../../EXPERIENCE/embedding-retrieval.md): for a question in everyday words, rewrite it in the index's vocabulary or use embeddings. No gain in model answer quality measured.
