# FERRY Ledger v0.5: persistence and compatibility assessment

Reviewed: `Ferry_Ledger_v0.51.zip`, SHA-256 `6d5c250908cf190abf3d6eb7cf3808d1a43d752f70a83528614f91aae26112ac`. The archive is named v0.51; the code inside says v0.5. It was not changed. FERRY calls itself a candidate prototype and lists transactional persistence as unbuilt, so the storage gaps below are expected at this stage. The trust gaps (F-03 to F-06) are not: the README promises that anchor problems are "never silent".

## Recommendations

| # | Change | Why | Needs your decision? |
|---|---|---|---|
| 1 | Replace `ed25519_pure.py` with `candidates/ed25519_fast.py` | Signed `record()` drops from 531 to 8 ms. Same keys and signatures, no format change. | no |
| 2 | Apply `proposed-fixes/trust-and-packages.patch` | Closes four ways to slip past the trust checks, and four smaller defects | **yes**, it changes trust rules |
| 3 | Decide what "forget" should mean (F-10) | Forgotten text is still in `ledger.jsonl` and in exported packages | **yes** |
| 4 | Do not let two processes write to one v0.5 ledger | They corrupt it permanently (F-01) | no |
| 5 | Pick a storage candidate when you need concurrent writers or crash safety | See the comparison. Both are kept, as experiments. | when the need arises |

## Baseline (B1)

| Check | Result |
|---|---|
| FERRY's six test files | 48 of 48 pass |
| Cathedral package replay | `ok: true`; 3 disagreements, 14 agreements, 114 unique, as published |

| Module | Lines | Job | Depends on |
|---|---:|---|---|
| `ed25519_pure.py` | 112 | keys, signatures | – |
| `provenance_ledger.py` | 741 | entries, objects, trust policy, anchors, forget, audit | `ed25519_pure` |
| `ferry_auditor.py` | 284 | compares claims from several inputs | – |
| `ferry_ledger.py` | 107 | auditor plus receipts | `ferry_auditor`, `provenance_ledger` |
| `evidence_package.py` | 185 | export and replay | `ferry_auditor`, `provenance_ledger` |

Storage is reached through a handful of `Ledger` methods, so a candidate can replace it by subclassing. `ed25519_pure` has a clean interface and can be swapped whole.

## Defects

All 14 reproduce with `probes.py`.

| ID | Severity | What happens | Fixed by |
|---|---|---|---|
| F-01 | High | Two processes recording at once fork the chain. Export then refuses for good. | storage candidates |
| F-02 | High | `forget-line` deletes the line and its stored copies, then can refuse to record that it did | storage candidates |
| F-03 | High | A forged anchor that names its signer `ledger` is accepted, so a package with entries removed verifies | patch |
| F-04 | High | A missing `anchor.json` is not reported, so the same cut needs no forgery | patch |
| F-05 | High | Deleting `trust.json` lifts every authority cap, unreported | patch |
| F-06 | Medium | An older signed trust policy can be put back, unreported | patch |
| F-07 | Medium | A crash while storing an object damages it for good; recording again does not repair it | storage candidates |
| F-08 | Medium | A half-written last line makes every command fail with a raw JSON error | storage candidates |
| F-09 | Medium | An entry edited to hold a duplicate key still verifies: `"origin":"Ryan","origin":"Kai"` | both |
| F-10 | Medium | Forgotten text stays readable in the ledger and in packages | **open** |
| F-11 | Medium | `ferry_ledger` with a repeated label silently drops the first input's claims | patch |
| F-12 | Medium | A valid package fails when one label is a prefix of another | patch |
| F-13 | Low | Lines starting `++` or `--` are missing from receipts | patch |
| F-14 | Low | Public keys that are not points on the curve are accepted | fast Ed25519 |

**The patch does not make a package prove who made it.** Someone who builds a whole package can sign it with their own keys. The reader must get your public key from somewhere other than the package.

**F-10 needs a choice.** Receipts hold the removed text, and the chain covers receipts. Options: store only a hash of removed lines from now on (old entries keep their text), or document that "forget" removes text from the working file and object store only.

With the patch and the fast Ed25519: FERRY's 48 tests pass, the published Cathedral package still verifies, and 5 of 14 probes still show a defect (F-01, F-02, F-07, F-08, F-10).

## Does the SQLite persistence work help FERRY? (B2)

**Its design does; `DurableLedger` itself does not fit.** FERRY must commit an entry and its object together and delete objects on forget. `DurableLedger` holds one append-only table. The candidate `sqlite_store.py` reuses its settings and method.

| Property | v0.5 files | `safe_files.py` | `sqlite_store.py` |
|---|---|---|---|
| Concurrent writers | corrupt the chain | wait in turn (`flock`) | wait in turn |
| Entry and object change together | no | object first, then entry | one transaction |
| Survives a power cut after `record()` returns | no, nothing is synced | yes | yes |
| Retry without duplicates | no | no | yes, `record(..., key=...)` |
| Recovers after a crash | manual | automatic, one case manual | automatic |
| Reads v0.5 ledgers | – | same files, same bytes | `import_files()`, `export_files()`, byte-identical |

## Matched comparison (B3)

Same inputs, interleaved runs, ext4 on this container. Compare columns, not absolute values.

**Correctness**

| Check | v0.5 files | safe files | SQLite |
|---|---|---|---|
| FERRY's own 48 tests | 48 | 48 | 41; the other 7 open `ledger.jsonl` or `objects/` directly and are covered by equivalents |
| Simulated power loss: failed states | 6,601 of 6,639 | 7 of 126 | 0 of 4,724 |
| About 30 random process kills, 3 writers | not tested: it corrupts without kills | 0 acknowledged records lost | 0 lost |

The 7 states: if a drive keeps the end of the last line but not its start, the ledger refuses to open and needs a manual repair. No acknowledged record is lost.

**`record()`, median ms**

| Entries | v0.5 files | safe files | SQLite |
|---|---:|---:|---:|
| 100, signed, v0.5 Ed25519 | 531 | 546 | 566 |
| 100, signed, fast Ed25519 | 7.7 | 9.6 | 6.5 |
| 100, unsigned | 2.6 | 5.6 | 1.2 |
| 1,000, unsigned | 11.7 | 19.9 | 1.1 |
| 10,000, unsigned | 127 | 205 | 1.3 |

**At 10,000 entries**

| | v0.5 files | safe files | SQLite |
|---|---:|---:|---:|
| Find a file's last receipt (ms) | 92 | 88 | 0.01 |
| Read all entries (ms) | 82 | 84 | 89 |
| Verify (ms) | 450 | 350 | 303 |
| Space on disk (MB) | 48.4 | 48.4 | 23.1 |

**Throughput**, unsigned, records per second: safe files 102 with one writer and 93 with four; SQLite 1,018 and 954.

**Complexity**, code lines beyond v0.5: shared 76, safe files 70, SQLite 144, fast Ed25519 64.

## Keep both

- **Safe files**: small ledgers on one machine that people read with ordinary tools. File-based records slow down with length, as in v0.5, because each one rereads the ledger.
- **SQLite**: several writers, more than about 1,000 entries, or callers that retry.
- For signed use at small sizes neither matters much: signing took more than 99% of the time.

## Limits

- All writers must use the same candidate. v0.5 takes no lock.
- `SafeFileLedger` is not safe to share between threads. SQLite's WAL mode needs a local file system.
- `ed25519_fast.py` is not constant-time, like the original. FERRY's README already says prototype only.
- No real power cut, macOS, Windows or network drive was tested. The simulator's assumptions are in `../packages/power-loss-simulator/README.md`.

## Reproduce

```bash
F=path/to/ferry-ledger-v0.5
python3 probes.py $F                                     # 14 of 14 show a defect
FERRY_DIR=$F python3 -m unittest test_candidates         # 27 tests; needs the cryptography package for one check
python3 run_ferry_suite.py $F original                   # also: files, sqlite; add --fast-ed25519 to finish in seconds
FERRY_DIR=$F python3 ../packages/power-loss-simulator/crashsim.py crash_targets.py --seeds 40
FERRY_DIR=$F python3 bench.py                            # about a minute
cp -r $F copy && patch -d copy -p1 < proposed-fixes/trust-and-packages.patch   # never on the original
```

Raw output: `probes_original.txt`, `results_bench.*`, `results_crash.*`, `proposed-fixes/probes_patched.txt`. Environment: Python 3.13.18, SQLite 3.55.0, Linux 6.18, ext4, 4 cores.
