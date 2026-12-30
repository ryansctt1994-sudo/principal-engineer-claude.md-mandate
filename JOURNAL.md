# Engineering journal

## 2026-12-30: ledger review (ENG-001 method) and persistence prototype (ENG-002)

**Objective.** Start with ENG-001 if FERRY Ledger v0.5 is available, otherwise take the most valuable accessible task.

**FERRY Ledger v0.5 and TECHNE were not found.**
- Searched: every branch of 20 of the account's GitHub repositories, both Google Drives and Dropbox by name and text, and three Drive packages opened in full (`FERRY_OUT_PACKAGE`, `FERRY_OUT_PACKAGE2`, `preserve-supplement`).
- Not searched: Drive archives over the connector's 10 MB limit, the other repositories (mostly forks), and files inside past Claude sessions.

**Approach.** Review the ledger that is accessible, `cathedral-verified/chronicle`, and use its faults as requirements for ENG-002.

**Baselines reproduced**

| Suite | Result |
|---|---|
| Chronicle `6bfebd4` | 33/33 |
| OMNIS `foundation/build-001` | 204 run, 17 skipped, 0 failed |
| OMNIS `chatgpt/chronicle-001` | 213 run, 17 skipped, 0 failed. Its notes said this full run was still owed. |

**Work done**
- `eng-001-chronicle-review/`: 10 defects, a correction and a patch.
- `eng-002-durable-ledger/`: SQLite ledger and power-loss simulator.
- `omnis-patch/`: one-line durability fix; the OMNIS suite still gives 204 run, 17 skipped, 0 failed.
- `techne-candidates/`: two entries, ready to move into TECHNE.

**Corrections made along the way**
- One probe called a refused malformed line a defect. The existing tests require that refusal, so the finding was narrowed to the exception type.
- A forced-timing probe for C-04 broke the locking rules it was testing. A test with real processes replaced it.
- Mutation testing found three gaps in the new tests. Review of the patch found a race when two processes create a ledger. All are closed.

**Remaining debt**
- Chronicle cannot recover by itself from a last line damaged by sector reordering.
- Nothing was tested with a real power cut, on macOS or Windows, or on a network file system.

**Next**
1. Apply the Chronicle patch: the data loss is on `main` now.
2. Apply the OMNIS patch.
3. Supply FERRY Ledger v0.5 and TECHNE. The probes and simulator can be adapted to FERRY.
4. ENG-003, claim alignment.

## 2026-12-30: Engineering Sprint 002

**Objective.** Package the finished work, assess FERRY v0.5, build claim alignment, extend TECHNE to v0.4. Full account: `sprint-002/REPORT.md`.

**Approach.** Uploads kept read-only in `_originals/`; all changes in copies. Each result file comes from a script in its package. Storage tested by random kills and by simulated power loss; claims by a held-out set, expert-labelled text and generated pairs.

**Baselines reproduced**

| Suite | Result |
|---|---|
| FERRY v0.5 | 48/48; Cathedral package replays as published |
| TECHNE v0.3.1 | all 8 example folders with tests pass |
| Chronicle `6bfebd4` | 33/33 |
| OMNIS `61879b9` | 204 run, 17 skipped, 0 failed |

**Work done**
- `packages/`: Chronicle, OMNIS, ledger 0.2.0, simulator 0.2.0, claim alignment 0.3.0.
- `ferry-assessment/`: 14 defects, two storage candidates, fast Ed25519, trust patch.
- `TECHNE_KB_V04/`: 17 entries, 5 examples, 7 revisions.

**Corrections made along the way**
- Sprint 1's OMNIS patch covered one of three databases; `omnis-patch/` is superseded by `sprint-002/packages/omnis-durability`.
- Sprint 1's ledger had six defects; `eng-002-durable-ledger/` is superseded by version 0.2.0.
- The claim library judged 26% of generated number pairs wrongly while scoring 82% on hand-written ones. Found through a small TECHNE example that failed its own test.
- Provoking the errors a caller is likely to meet found 13 more faults in packages whose tests passed.
- The simulator's sampling depended on set order. Results now repeat byte for byte.

**Remaining debt**
- No real power cut, macOS, Windows or network drive.
- Claim pairs have one annotator, who also wrote the library.
- `praxis.ResultsLog` in OMNIS never syncs its directory; left alone because a pinned digest covers that file.
- Strict type checks pass only for the ledger.

**Next.** The five decisions in the report, then real power-cut trials and a second annotator.

## 2026-12-30: Pull requests

**Work done.** Opened two drafts: [Chronicle #24](https://github.com/ryansctt1994-sudo/cathedral-verified/pull/24) and [OMNIS #18](https://github.com/ryansctt1994-sudo/OMNIS/pull/18). Neither is merged.

**Observed.** Several open Chronicle drafts harden the same file. With the same nine probes, #9 and #11 still show 3 faults, #16 shows 5 and #19 shows 9. #9, #11 and #16 conflict with `main` at `6bfebd4`.

**Corrections.** `probes.py` crashed on #16 because its fake file could not be iterated. Fixed; the stored verdicts for the original and corrected versions are unchanged. The race test on #16 finished only 2 rounds, too few to conclude anything.

**Next.** The owner picks one Chronicle fix; the overlapping drafts can then be closed or rebased.
