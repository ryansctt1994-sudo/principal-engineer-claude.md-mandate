# Durable ledger (ENG-002)

An append-only, hash-chained ledger on SQLite. One file, `durable_ledger.py`, standard library only.

```python
from durable_ledger import DurableLedger
with DurableLedger("ledger.db") as led:
    led.append({"event": "paid"}, key="invoice-17")   # safe to retry
    anchor = led.anchor()                             # store this elsewhere
    led.verify(anchor)
```

## Guarantees and evidence

| Guarantee | Evidence |
|---|---|
| **Durable:** once `append()` returns, the entry survives a power cut | 2,005 simulated crash states, 0 failures |
| **Atomic:** a batch is wholly present or wholly absent | same simulation; unit tests |
| **Concurrent writers** queue up and form one chain | four processes, 68 random SIGKILLs, 24,705 acknowledged, 0 lost |
| **Idempotent:** retrying with the same `key` adds nothing; the same key with a different payload is refused | same kill test: 0 duplicates |
| **Tamper-evident:** any edit to a stored entry fails `verify()` | every column of every entry edited in turn |
| **Portable:** `export_jsonl()` output verifies in Chronicle, a separate implementation | 200 random entries, same head hash |

These hold for the default settings, on a local file system, with a drive that honours flushes.

## Limits

- Someone who can write the file can rebuild the whole chain or cut its end. Only an anchor kept elsewhere reveals that.
- Idempotency keys are not covered by the hash chain.
- `verify()` reads every entry: about 0.5 s for 50,000.
- WAL mode needs a local file system, and write access to the directory.
- If `append()` raises during commit, the entry may or may not be stored. Retry with the same key.
- Not simulated: drives that ignore flushes, bit rot, a second crash during recovery. No real power cut was tested.

## Which SQLite settings are safe

`crashsim/` records the real writes and syncs of a run, rebuilds the disk states a power cut could leave after each one, and opens every state with the ledger. "Failed" counts states that lost an acknowledged entry, or would not open or accept a new one.

| Configuration | States | Failed |
|---|---:|---:|
| WAL, `FULL` (default here) | 2,005 | 0 |
| DELETE, `EXTRA` | 2,893 | 0 |
| **DELETE, `FULL`** (what plain `sqlite3.connect()` gives) | 2,905 | **12** |
| WAL, `NORMAL` (negative control) | 3,234 | 1,569 |
| DELETE, `OFF` (negative control) | 50,482 | 44,803 |

DELETE with `FULL` commits by deleting the journal but does not sync that deletion. If the power fails then, the journal can reappear and undo the last commit. [SQLite's documentation](https://www.sqlite.org/pragma.html#pragma_synchronous) describes `EXTRA` as the remedy. The database stays consistent; only the newest commit is at risk.

**This affects OMNIS.** `LedgerV2` uses these defaults and lost an acknowledged commit in 12 crash states (`crashsim_omnis.txt`). With `PRAGMA synchronous=EXTRA` it lost none. `../omnis-patch/` holds that one-line change against `61879b9`.

## Speed

Microseconds per entry on this container's ext4 disk (`bench_results.txt`; compare rows, not absolute values):

| | Median | p99 |
|---|---:|---:|
| bare write + fsync | 133 | 890 |
| Chronicle original | 220 | 754 |
| Chronicle corrected | 206 | 983 |
| SQLite WAL FULL | 180 | 765 |
| SQLite DELETE EXTRA | 937 | 2640 |
| SQLite WAL NORMAL (not durable) | 85 | 257 |
| SQLite WAL FULL, batches of 100 | 21 | 68 |

WAL with `FULL` costs little more than a bare write and sync. DELETE with `EXTRA` is several times slower, so WAL is the default.

## Run

```bash
CHRONICLE_DIR=path/to/chronicle python3 -m unittest          # 20 tests, under 1 s
python3 mutate.py ../eng-001-chronicle-review/fixed          # 30 of 30 injected faults caught
python3 crashsim/killtest.py sqlite 15                       # real processes, SIGKILL
python3 crashsim/crashsim.py --seeds 40 --chronicle original=DIR   # about 35 s; Linux and gcc
```

Results are in `crashsim_results.txt` and `.json` (random seed fixed in the code). Environment: Python 3.13.18, SQLite 3.55.0, Linux 6.18.
