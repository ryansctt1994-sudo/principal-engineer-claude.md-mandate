# Durable append to a shared log
When to load: several processes add records to one file, and a record must not vanish once it is reported as saved.
Standing: locally exercised with four writers under random kills and in simulated power loss (Linux only).

**Principle.** Report success only after the record *and* the file's name are synced. Repair only after proving that no writer is active.

**Default choice: SQLite** in WAL mode with `synchronous=EXTRA`. It was as fast as a hand-written JSON-lines log (261 against 304 µs per entry) and handles every row below except the key. Write your own format only when plain text is a requirement.

| Fault | Rule for a hand-written log |
|---|---|
| a write stops half-way, disk full | cut back to the last good length before anything else is written |
| `fsync` fails | take the record back and report the error; do not just sync again |
| two writers | lock, read what others added, then append |
| unfinished last line on opening | it may be a crash or a writer at work: lock first, then repair |
| new file | sync its directory before reporting success |
| crash after saving, before the caller hears | the caller sends a key; a repeat finds the first copy |
| damaged last record | a checksum per record, separate from any tamper check |

**Trade-offs.** One sync per record costs most of the time; batches of 100 were about ten times cheaper. A text log can be read by any tool but has to be read whole.

**Failure modes.** File locks are advisory: one old version that ignores them breaks the scheme. Do not count on them over network drives. Without a checksum, a record whose start is missing looks like tampering, and a person has to decide.

Sources: [Rebello et al., ATC 2020](https://www.usenix.org/conference/atc20/presentation/rebello), [SQLite WAL](https://www.sqlite.org/wal.html).
Related: [Database transactions](../KNOWLEDGE/database-transactions.md), [concurrency control](../KNOWLEDGE/concurrency-control.md), [distributed fundamentals](../KNOWLEDGE/distributed-fundamentals.md), [crash-state enumeration](crash-state-enumeration.md).
