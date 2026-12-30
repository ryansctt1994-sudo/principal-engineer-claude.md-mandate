# Chronicle corrective release candidate

A corrected `chronicle.py`, built from `github.com/ryansctt1994-sudo/cathedral-verified`, commit `6bfebd4c7054647854d1fac49a39183495e1ae59` (`main` on 2026-12-30), plus `chronicle-durability.patch`.

**Apply this one first.** `main` can lose acknowledged entries in ordinary use: merely opening a ledger while another process is writing can delete the entry being written (C-04, introduced by PR #23).

| Check | `main` | Corrected |
|---|---|---|
| Upstream's 33 checks | 33 pass | 33 pass |
| 15 new checks | 13 fail | 15 pass |
| Defect probes | 9 of 9 show a defect | 0 of 9 |
| C-04 with real processes, rounds that lost entries | 88 of 133 | 0 of 83 |
| Four writers under random `SIGKILL` | the chain forks | 110 kills, 27,601 acknowledged, 0 lost |
| Simulated power loss, ordered writes | 8 of 41 states fail | 0 of 33 |
| Simulated power loss, reordered sectors | 58 of 117 states fail | 50 of 109, see Limits |
| Injected faults that the tests catch | – | 12 of 12 |

## Findings

| ID | Severity | What happens on `main` |
|---|---|---|
| C-04 | High | **Opening a ledger can delete another process's acknowledged entry.** The torn-line repair runs without a lock. |
| C-01 | High | If a write fails part-way (disk full) and the program carries on, the next entry is glued to the fragment. The file no longer loads. |
| C-03 | High | Two open writers produce two entries with the same index. `verify()` then fails for good. |
| C-05 | Medium | Integer dictionary keys verify in memory but fail after a reload, which looks like tampering. |
| C-06 | Medium | A line edited to `{"amount": 999999, "amount": 100}` still verifies. |
| C-08 | Medium | A new ledger file's directory entry is never synced, so a power cut can remove the whole file. |
| C-02 | Low | After a failed append, `head()` and anchors include an entry that is not on disk. |
| C-07 | Low | A valid JSON line of the wrong shape raises `TypeError`, not `ValueError`. |
| C-09 | Low | Changing the dictionary passed to `append()` changes history in memory. |
| C-10 | Low | An anchor stops verifying as soon as the ledger honestly grows. |

## What changed

- Writers and the torn-line repair take an exclusive `flock`. A writer first reads what others have appended.
- A failed append is taken back. If that also fails, the object refuses further appends until reopened.
- Duplicate keys, wrong-shaped lines and non-string payload keys are refused.
- New: `verify_extends_anchor()` checks that the anchored entries are an unchanged prefix. New exception `LedgerCorrupt`, a `ValueError`.
- `VERIFICATION_REPORT.md` gave both 33/33 and "26 passed"; it now matches the run.

## Compatibility

| | |
|---|---|
| File format | unchanged; existing ledgers and anchors still verify |
| Public API | nothing removed, no signature changed, two names added |
| Behaviour | payloads with non-string keys now raise `TypeError` at `append()`; ledgers with duplicate keys no longer load |
| **Mixed versions** | **every writer must run the corrected version.** An old one takes no lock. |
| Python | 3.9 to 3.14 tested; standard library only |
| Unmerged branches | five older branches also change `chronicle.py` and would conflict: `codex/reconcile-chronicle-rtl-20261009`, `fix/ci-failure-sweep-20261114`, `review/chronicle-typed-verify-20261010`, `review/p0-002-chronicle-append-hardening-20261008`, `test/chronicle-anchor-trust-boundary-20261108` |

## Limits

- **Reordered sectors.** If a drive keeps the end of a line but not its start, the ledger refuses to open. No acknowledged entry is lost, but someone must repair the file by hand. The line has no checksum apart from the tamper check, so the code cannot tell this from tampering.
- **Retries.** After a crash the caller cannot know whether its last append landed. The kill test produced 18 duplicates this way. If you need safe retries, use `../durable-ledger`.
- Opening reads the whole file, as before.
- A payload may still hold NaN, as before. Python writes it, but it is not valid JSON, so other readers refuse the line.
- Windows has no `flock`, so nothing is locked there. macOS, Windows, network drives and real power cuts were not tested.

## Reproduce

```bash
./reproduce.sh                             # clones upstream, patches it, runs everything; about 2 minutes
./reproduce.sh /path/to/cathedral-verified # or uses a local clone, which it only reads
```

To apply it: `git apply chronicle-durability.patch` on `6bfebd4`. Needs Python; the simulation also needs gcc and `../power-loss-simulator`. Raw output is in `results/` (Python 3.13.18, Linux 6.18, ext4, 4 cores).

Licence: MIT, as upstream (`LICENSE`).
