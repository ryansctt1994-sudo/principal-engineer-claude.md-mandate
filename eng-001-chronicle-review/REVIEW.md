# Review of Chronicle (cathedral-verified/chronicle)

Reviewed: commit `6bfebd4` of `cathedral-verified`, the `main` branch on 2026-12-30.
This is a substitute target. FERRY Ledger v0.5, named in ENG-001, was not found (see `../JOURNAL.md`).

**Result.** The published suite reproduces (33/33). The hash chain, Merkle tree and anchors do what they claim. The file handling does not: acknowledged entries can be lost in ordinary use. The worst case is a regression from PR #23, and it is on `main` now.

## Findings

Every finding is reproduced by `probes.py` or `race_c04.py`.

| ID | Severity | What happens |
|---|---|---|
| C-04 | High | **Opening a ledger can delete another process's acknowledged entry.** The torn-line repair added in PR #23 runs without a lock, so it truncates an append that is still being written. |
| C-01 | High | If a write fails part-way (disk full) and the program carries on, the next entry is glued to the fragment. The acknowledged entry is lost and the file no longer loads. |
| C-03 | High | Two open writers produce two entries with the same index. The ledger then fails `verify()` permanently. |
| C-06 | Medium | A line edited to `{"amount": 999999, "amount": 100}` still verifies. Python keeps the last duplicate key; other parsers and human readers may see the first. OMNIS fixed the same defect as I-001. |
| C-08 | Medium | A new ledger file's directory entry is never synced, so a power cut can remove the whole file after entries were acknowledged. |
| C-05 | Medium | Integer dictionary keys (`{2: …, 10: …}`) verify in memory but fail after a reload, which looks like tampering. |
| C-02 | Low | After a failed append, `head()` and anchors include an entry that is not on disk. |
| C-09 | Low | Changing the dictionary passed to `append()` changes history in memory. |
| C-07 | Low | A valid JSON line of the wrong shape raises `TypeError`, not the `ValueError` that the tests promise. |
| C-10 | Low | An anchor stops verifying as soon as the ledger honestly grows, and the message says "truncation/insertion detected". |

C-04 with ordinary processes and no forced timing (three readers opening the file, one writer appending 4 MB entries):

| Version | Rounds that lost acknowledged entries |
|---|---|
| Before PR #23 (`f33260f`) | 0 of 36 |
| Current `main` (`6bfebd4`) | 15 of 37 (an earlier, longer run: 112 of 172) |
| Corrected | 0 of 49 |

Large entries make the window easy to hit. Small entries are usually written in one step, so the loss is much rarer with them, not impossible.

## Correction

`chronicle-durability.patch` applies to `6bfebd4`. The file format is unchanged: existing ledgers and anchors still verify.

- Writers and the torn-line repair take an exclusive `flock`. A writer first reads what others have appended.
- A failed append is taken back. If that also fails, the object refuses further appends until reopened.
- Duplicate keys, wrong-shaped lines and non-string payload keys are refused.
- `verify_extends_anchor()` is new: it checks that the anchored entries are an unchanged prefix.

The patch also corrects the verification report, which gave both 33/33 and "26 passed".

| Check | Original | Corrected |
|---|---|---|
| Original 33 checks | 33 pass | 33 pass |
| 15 new checks | 13 fail | 15 pass |
| Defect probes | 9 of 9 show a defect | 0 of 9 |
| Four writers, random SIGKILL | chain forks | 16,416 acknowledged, 0 lost, 67 kills |
| Simulated power loss, ordered writes | 8 of 41 states fail | 0 of 33 |
| Simulated power loss, reordered sectors | 58 of 117 states fail | 50 of 109 |

## What remains

- **Reordered sectors.** If a file system persists the end of a line but not its start, the ledger refuses to open. No acknowledged entry is lost, but someone must repair it by hand. JSON lines carry no checksum separate from the tamper check, so this cannot be told apart from tampering. `../eng-002-durable-ledger` avoids the problem.
- **Mixed versions.** Every writer must run the corrected version. An old one takes no lock.
- **Retries.** After a crash the caller cannot tell whether its last append landed. The kill test produced 14 duplicates this way. There are no idempotency keys.
- **Not tested:** network file systems, macOS, Windows (no locking there), and real power cuts.

## Reproduce

```bash
python3 probes.py DIR            # DIR holds the chronicle.py to test
python3 race_c04.py DIR 12
git -C CLONE apply chronicle-durability.patch && make -C CLONE test-chronicle
```

Environment: Python 3.13.18, Linux 6.18, ext4.
