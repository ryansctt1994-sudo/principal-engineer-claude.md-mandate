# Durable ledger 0.2.0

An append-only, hash-chained ledger on SQLite. One file, `durable_ledger.py`, standard library only.

```python
from durable_ledger import DurableLedger
with DurableLedger("ledger.db") as led:
    led.append({"event": "paid"}, key="invoice-17")   # safe to retry
    anchor = led.anchor()                             # store this somewhere else
    led.verify(anchor)
```

## Guarantees and evidence

| Guarantee | Evidence |
|---|---|
| **Durable:** once `append()` returns, the entry survives a power cut | 2,005 simulated crash states, 0 failures; three weaker settings fail, as they should |
| **Atomic:** a batch is wholly present or wholly absent | same simulation; unit tests |
| **Concurrent writers** queue up and form one chain | four processes, 115 random `SIGKILL`s, 54,017 acknowledged entries, 0 lost |
| **Idempotent:** retrying with the same `key` adds nothing; the same key with another payload is refused | same test: 0 duplicates |
| **Tamper-evident:** any edit to a stored entry fails `verify()`, except to its idempotency key | every hashed column of every entry edited in turn |
| **Portable:** `export_jsonl()` output verifies in Chronicle, a separate implementation | 200 random entries, same head hash |
| The tests notice broken code | 31 of 31 injected faults caught |

These hold for the default settings, on a local file system, with a drive that honours flushes.

## Changes since 0.1 (sprint 1)

**Six defects in 0.1, all mine, are fixed.** None lost data in the sprint 1 tests.

| 0.1 | 0.2 |
|---|---|
| Processes that opened a new ledger at the same moment could get "database is locked" (34 of 900 opens) | they wait their turn (0 of 4,800) |
| Opening an existing ledger, even just to read it, waited for any writer | opening and reading need no write lock |
| Integer keys inside a payload worked until two of them sorted differently as text: ids 1 to 9 passed, 10 failed | always refused; use text keys |
| `verify({})` and a negative count passed, as if no anchor had been given | `ValueError` |
| `synchronous="FULLL"` was quietly turned into `NORMAL`, which is not durable; so was the refusal of WAL by some file systems | an error |
| `journal="DELETE"` kept level `FULL`, which can undo the last commit | the default level is `EXTRA`, durable in every mode and no slower in WAL |

Idempotency keys must be strings too; 0.1 accepted integers and returned them as text after a restart. Code that used integers for either now gets a `TypeError`; wrap them in `str()`. Files from either version open in the other.

## Interface

| Call | |
|---|---|
| `DurableLedger(path, journal="WAL", synchronous="EXTRA", timeout=30)` | opens, or creates; the options exist to measure weaker settings |
| `append(payload, key=None, timestamp=None)`, `append_batch([(payload, key), ...])` | return the stored `Entry` or entries |
| `verify(anchor=None)` | recomputes the chain; returns the current anchor |
| `anchor()`, `export_jsonl(path)`, `len()`, iteration, `close()` | |

| Error | Meaning |
|---|---|
| `LedgerCorrupt` | stored entries do not verify, or do not match the anchor |
| `KeyConflict` | the key was used for another payload |
| `NotALedger` | the file is something else, or another version; it is not touched |
| `TypeError`, `ValueError` | JSON cannot store the payload unchanged (tuples are accepted and become lists); a malformed key, anchor or setting |
| `sqlite3.OperationalError` | the file cannot be opened, another writer held the lock past the timeout, the disk is full, or an I/O error. Nothing was half-written; retry with the same key. |

The type hints pass `mypy --strict`.

## Limits

- Someone who can write the file can rebuild the whole chain or cut its end. Only an anchor kept elsewhere reveals that.
- Opening a path that does not exist creates an empty ledger, which verifies. Pass an anchor when you check someone else's file.
- Idempotency keys are not covered by the hash chain.
- `verify()` reads every entry: about 0.5 s for 50,000.
- `export_jsonl()` does not sync the copy; check it before you rely on it.
- WAL mode needs a local file system, and write access to the directory even for reading.
- Use one `DurableLedger` per thread and per process; do not carry one across `fork()`.
- If `append()` raises during commit, the entry may or may not be stored. Retry with the same key.
- Not tested: macOS, Windows, network drives, real power cuts. The simulator's own limits are in its README.

## Speed

Microseconds per entry on this container's ext4 disk (`results/bench.txt`; compare rows, not absolute values):

| | Median | p99 |
|---|---:|---:|
| bare write + fsync | 207 | 781 |
| Chronicle original | 325 | 1,018 |
| Chronicle corrected | 304 | 933 |
| **this ledger, default** | 261 | 955 |
| DELETE journal, `EXTRA` | 1,164 | 3,212 |
| WAL, `NORMAL` (not durable) | 115 | 274 |
| this ledger, batches of 100 | 24 | 75 |

## Requirements and reproduction

Python 3.9 to 3.14 tested. SQLite 3.37 or later (`python3 -c "import sqlite3; print(sqlite3.sqlite_version)"`); 3.50 to 3.55 tested. No packages.

```bash
./reproduce.sh       # everything above, about 2 minutes; the simulation needs gcc and ../power-loss-simulator
python3 -m unittest  # 28 tests, 5 s
```

`interop/` holds an unmodified copy of Chronicle (MIT) for the cross-check. No licence has been chosen yet for the ledger itself; that is the owner's decision.
