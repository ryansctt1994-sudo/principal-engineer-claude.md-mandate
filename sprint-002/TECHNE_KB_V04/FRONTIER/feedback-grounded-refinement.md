# Feedback-grounded refinement beyond self-critique
When to load: revising an LLM's answer, code, reasoning, or remembered procedure; repeated self-correction attempts.
Standing: lead — research-supported candidate; local LLM-arm comparison not executed.

**Evidence from different settings:**
- Self-Refine (NeurIPS 2023) reports task-performance improvements through iterative model-generated feedback in its tested tasks.
- Huang et al. (ICLR 2024) report that intrinsic correction without external feedback can fail or worsen reasoning on their evaluated tasks.
- Reflexion (NeurIPS 2023) reports improvements in its task settings by storing feedback-conditioned reflections for later attempts without weight updates.

These results have different tasks, models, evaluation methods and feedback signals; they do not establish a universal verdict about introspection. The transferable design choice is to distinguish critique (a proposed revision) from verification (additional observable evidence).

**What to retain:** When a candidate is wrong or uncertain, identify a concrete test or source that could distinguish it from a revised candidate. Preserve the old correct behavior so revisions cannot silently regress. After checking, distill the reusable causal insight or limitation into memory. For subjective work, criterion-guided critique can be valuable without a formal oracle; label the kind of evidence appropriately. If no external evidence is available, present uncertainty rather than pretending repeated reflection provides independent confirmation.

**What to defer:** autonomous self-modification, adopting benchmark gains as TECHNE results, and indefinite critique loops. Future evaluation: compare first attempt, revise-only, and revise-with-check under comparable resources on independently authored tasks; use the persistent knowledge base where relevant.

Sources: [Self-Refine](https://proceedings.neurips.cc/paper_files/paper/2023/hash/91edff07232fb1b55a505a9e9f6c0ff3-Abstract-Conference.html), [Huang et al.](https://proceedings.iclr.cc/paper_files/paper/2024/hash/8b4add8b0aa8749d80a34ca5d941c355-Abstract-Conference.html), [Reflexion](https://proceedings.neurips.cc/paper_files/paper/2023/hash/1b44b878bb782e6954cd888628510e90-Abstract-Conference.html).
Related: [Counterexample reasoning](../PATTERNS/counterexample-reasoning.md), [Context-grounded reasoning](../SKILLS/context-grounded-reasoning/SKILL.md), [Procedural memory](procedural-memory.md), [Testing experience](../EXPERIENCE/testing.md).

## v0.3 disposition
A [20-task draft protocol](../REVIEW/refinement-pilot/PROTOCOL.md) and separate question bank/reviewer key are preserved outside ordinary retrieval. They were frozen before any model trials. Fresh independent contexts and scoring remain required; no local first-attempt/revision performance claim.
