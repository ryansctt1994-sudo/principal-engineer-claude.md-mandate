# Durability repairs: the next defect sits beside the first
When to load: fixing a data-loss bug, reviewing such a fix, deciding whether a repair is finished.
Standing: locally exercised on Chronicle, OMNIS, FERRY and our own ledger.
Confidence: high for the tested versions on Linux; none for macOS, Windows, network drives or real power cuts.
Last_verified: 2026-12-30.
Disposition: retained as distilled knowledge.
Corrective: yes.

**Observed**
- *A repair made things worse.* Chronicle learned to cut half-written lines when opening its file. It did so without a lock, and deleted entries that other processes had finished writing.
- *A fix was incomplete.* Our first OMNIS patch set the sync level in one class. Two others (`Stage`, `Journal`) opened the database with the same line and the same fault.
- *New code had its own defects.* The first version of our ledger passed its tests and a kill test, and still had six: an opening race, an empty anchor accepted, a misspelt sync level accepted, a weak default in one journal mode, readers that had to wait for writers, and integer keys that worked for ids 1 to 9 and failed at 10.

| | Before | After |
|---|---|---|
| Chronicle, rounds in which a finished entry was lost | 88 of 133 | 0 of 83 |
| Chronicle, defect probes that show a fault | 9 of 9 | 0 of 9 |
| OMNIS, crash states that lose a finished commit | 40 of 10,749 | 0 of 10,709 |
| Ledger, failures when processes open a new file together | 34 of 900 | 0 of 4,800 |

**Correction / action**
1. After each fix, search the code for the same construct, and test every place, not the one that was reported.
2. Review a repair as new code. Ask what it assumes about other processes.
3. Use both kinds of test: random kills find races, simulated power loss finds missing syncs. Neither replaces the other.
4. Write the probe first and keep it: it must fail before the fix.
5. Before a release, provoke every error a caller can meet: missing folder, wrong file, full disk, lock held by someone else, wrong types. That took minutes and found the last two of the six, which 26 injected faults and 2,005 crash states had not.

Evidence: Sprint 002 packages `chronicle-corrective-release`, `omnis-durability`, `durable-ledger` 0.2.0 (raw results inside; not part of this knowledge base).
Related: [Durable state skill](../SKILLS/durable-state/SKILL.md), [concurrency control](../KNOWLEDGE/concurrency-control.md), [persistent storage](../KNOWLEDGE/persistent-storage.md), [behavior-preserving change](../PATTERNS/behavior-preserving-change.md).
