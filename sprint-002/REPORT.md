# Engineering Sprint 002: report

2026-12-30. All eight deliverables are finished, and each one reproduces from a fresh folder. Nothing has been merged. The work and two draft pull requests were published afterwards, with the owner's permission. The two uploaded archives are unchanged.

**Most urgent:** Chronicle's `main` branch can lose saved entries in ordinary use. A tested patch is ready.

## Decisions for you

| # | Question | My recommendation |
|---|---|---|
| 1 | Open a draft pull request with the Chronicle patch? | Done: [draft #24](https://github.com/ryansctt1994-sudo/cathedral-verified/pull/24). Review and merge it first. |
| 2 | The same for OMNIS? | Done: [draft #18](https://github.com/ryansctt1994-sudo/OMNIS/pull/18). Three lines, no change to data or interface. |
| 3 | Apply the FERRY trust patch? It changes trust rules: a missing anchor or trust policy, or an older policy put back, is then refused. | Yes. Today all three pass unnoticed. |
| 4 | What should "forget" mean in FERRY? The removed text still sits in the ledger's receipts and in exported packages. | Store only a hash of removed lines from now on. Old entries keep their text. |
| 5 | Which licence for the ledger, the simulator and the claim library? | Yours to choose. The two patches follow their projects (MIT). The 17 claim pairs quoted from the Cathedral package are left out of the public repository. |

## Implementation

| Deliverable | Where | What it is |
|---|---|---|
| 1. Chronicle release candidate | `packages/chronicle-corrective-release` | patch for `cathedral-verified` at `6bfebd4`, ten findings fixed |
| 2. OMNIS corrective patch | `packages/omnis-durability` | patch for `foundation/build-001`, all three databases |
| 3. Transactional ledger 0.2.0 | `packages/durable-ledger` | one file, standard library only |
| 4. Power-loss simulator 0.2.0 | `packages/power-loss-simulator` | records a program's file operations and rebuilds the disk states a crash could leave |
| 5. FERRY assessment | `ferry-assessment` | baseline, 14 defects, two storage candidates, a faster Ed25519, a proposed patch |
| 6. Claim alignment 0.3.0 | `packages/claim-alignment` | library, 168 labelled pairs, evaluation harness |
| 7. TECHNE v0.4 | `TECHNE_KB_V04` | 17 new entries, 5 runnable examples, 7 older entries revised, none removed |
| 8. This report | `REPORT.md` | |

## Results

| | Before | After |
|---|---|---|
| **Chronicle:** rounds in which a saved entry was lost, real processes | 88 of 133 | 0 of 83 |
| Chronicle: defect probes that show a fault | 9 of 9 | 0 of 9 |
| **OMNIS:** simulated power cuts that undo a finished commit | 40 of 10,749 | 0 of 10,709 |
| **Ledger:** simulated power cuts that lose an entry | – | 0 of 2,005 |
| Ledger: entries lost in 115 random kills | – | 0 of 54,017 |
| **FERRY:** signed `record()`, median | 531 ms | 8 ms |
| FERRY: probes that show a defect, with the patch and the fast Ed25519 | 14 of 14 | 5 of 14; storage candidates fix four more, F-10 waits for decision 4 |

**FERRY storage.** Keep both. SQLite suits several writers, more than about 1,000 entries, or callers that retry: unsigned `record()` stays near 1.3 ms at 10,000 entries, against 127 ms for the files. Files suit small ledgers that people read with ordinary tools. The standalone ledger does not fit FERRY, which must save an entry and its object together; the candidate reuses its settings, not its code.

**Claim alignment**

| | This library | Language model alone |
|---|---:|---:|
| Own held-out pairs (84): accuracy | 82% | 42% |
| Own held-out pairs: non-contradictions called contradictory | 3% | 25% |
| Expert-labelled scientific text (321): contradictions found | 34% | 73% |
| Expert-labelled text: non-contradictions called contradictory | 5 to 6% | 9 to 28% |

The first two rows are the one clean run, version 0.1.0. The others are version 0.3.0. **It is useful for short technical statements and worse than the plain model at finding contradictions in long sentences.** That does not justify connecting it to FERRY or WEAVER yet.

## Verification

- Every package was copied to a fresh folder and run there, Chronicle and OMNIS from new GitHub clones. The simulation results repeat byte for byte.
- The two storage test suites were themselves tested: they catch 31 of 31 deliberate faults in the ledger and 12 of 12 in Chronicle. The simulator flags the settings known to be unsafe.
- Each package holds a `MANIFEST.sha256`. Check it with `sha256sum -c MANIFEST.sha256`.
- Environment: Linux 6.18, ext4, 4 cores, Python 3.13.18, SQLite 3.55.0. The packages also pass on Python 3.9 to 3.12 and 3.14 (the simulator needs 3.10). The FERRY candidates and OMNIS ran on 3.13 only.

## Release review

| | Interface | Dependencies | Documented errors | Maintainability |
|---|---|---|---|---|
| Chronicle | nothing removed, no signature changed, two names added; **all writers must upgrade together** | none | yes | 362 lines; five old branches would conflict |
| OMNIS | unchanged | as before | unchanged | three lines and a test |
| Ledger | reads and writes 0.1 files; stricter about keys | none | yes | 277 lines, strict type check passes |
| Simulator | first standalone release, run in place | gcc, Linux | yes | dense code; strict type check not clean |
| Claim library | first release, prototype | none; models optional | yes | long pattern lists; strict type check not clean |

I also provoked the errors a caller is likely to meet: wrong types, foreign files, a full disk, a lock held elsewhere, oversized input. **That found 13 faults the test suites had missed (ledger 3, claim library 5, simulator 4, Chronicle 1), all fixed with tests.** The worst: opening the ledger waited for any writer, integer keys failed only from 10 on, the claim library hung on very long input, and it called a 4,500-digit number equivalent to 5.

## Technical findings

1. **SQLite's defaults can undo a finished commit** if the power fails just then. `synchronous=EXTRA`, or WAL mode with `FULL`, prevents it. SQLite documents this.
2. **A repair is new code.** Chronicle's data loss came from an earlier fix that repaired files without a lock.
3. **Measure before replacing.** FERRY's slow `record()` looked like a storage problem. At 100 entries, signing took 99% of the time.
4. **A good held-out score can hide a whole class of errors.** The claim library scored 82% while judging 26% of generated number pairs wrongly. It now gets all 20,000 right.
5. **How a question is worded decides which search works.** On TECHNE, word search and embeddings put a similar share of the right entries in the first five results when the query uses the entries' own terms (72.5% and 70%). In everyday words it is 26% against 59%.

## My own errors, corrected here

- Sprint 1's OMNIS patch covered one of three databases. **Use the new one.**
- Sprint 1's ledger had six defects. None lost data in its tests. They are listed in its README.
- Claim library versions before 0.3.0 misread numbers, as in finding 4.

## Limits

- **No real power cut was tested**, nor macOS, Windows or network drives.
- Chronicle can still refuse to open if a drive keeps the end of a line but not its start. Nothing saved is lost, but a person must repair the file.
- One author, an AI, wrote the claim pairs, their labels and the library. The scientific text is the only independent check.
- Most papers behind the new TECHNE entries were checked through abstracts and excerpts, not read in full. The source registry says so.
- Whether TECHNE improves a model's answers is still unmeasured.

## Next steps

1. Decisions 1 to 5.
2. Pull the plug on a real machine a few dozen times while the ledger writes, to check the simulator against reality.
3. Have a second person label the 84 held-out claim pairs.
4. Try the claim library on real FERRY disagreements, as a reviewer's aid.
