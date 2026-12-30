# Durable append to a shared log

**Problem class.** Several processes add records to one file, and a record must not vanish once it is reported as saved.

**Principle.** Success may be reported only after the record, and the file's name, are synced. Any repair must first prove that no writer is active.

**Default choice.** Use SQLite in WAL mode with `synchronous=FULL`. In our measurements it was as fast as a hand-written JSON-lines log, and it handles every fault below. Write your own file format only if you need plain text or have no SQLite.

**If you do write your own**

| Fault | Rule |
|---|---|
| A write stops half-way (disk full) | Truncate back to the last good length before anything else is written. |
| `fsync` fails | Treat the record as not saved and take it back. Do not just call `fsync` again. |
| Two writers | Take an exclusive lock, then read what others added, then append. |
| Unfinished last line on opening | It may be a crash or a writer still at work. Take the lock before repairing. |
| New file | Sync the directory before reporting success. |
| Crash after saving, before the caller hears | Give each request a key, so a retry finds the first copy. |
| Damaged last record | Store a checksum per record, separate from any tamper check. |

**Failure to remember.** A crash repair added to Chronicle truncated the file on opening, without a lock. It fixed crashes and began deleting other processes' finished records. *A reader that repairs is a writer.*

**Limits.** File locks are advisory: one program that ignores them breaks the scheme. Do not rely on them over network file systems.

**Example.** `eng-001-chronicle-review/` (before and after) and `eng-002-durable-ledger/durable_ledger.py`.

**Related.** `crash-state-enumeration.md`, write-ahead logging, idempotency keys.

**Sources.** Rebello et al., [Can Applications Recover from fsync Failures?](https://www.usenix.org/conference/atc20/presentation/rebello), USENIX ATC 2020. SQLite, [Write-Ahead Logging](https://www.sqlite.org/wal.html).
