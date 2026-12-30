# Transactions and SQLite's settings
When to load: storing state in SQLite, choosing a journal mode, "database is locked", a commit that vanished.
Standing: official documentation; the durability table was measured locally by simulated power loss (SQLite 3.55.0, Linux).

**Principle.** A transaction makes several writes one: all or none happen, and after `COMMIT` returns they stay. Databases get there by writing twice.
- *Rollback journal*: save the old pages, then overwrite the database. **Deleting the journal is the commit.**
- *Write-ahead log (WAL)*: append the new pages to a log. **A commit record in the log is the commit.** A later checkpoint copies the pages home.

| Journal mode | `synchronous` | Finished commits survive a power cut? | Failed / simulated states |
|---|---|---|---:|
| **WAL** | **EXTRA** or FULL | yes | 0 / 1,254 |
| WAL | NORMAL | no; the file stays intact, recent commits can vanish | 1,296 / 2,196 |
| **DELETE, the default** | **FULL, the default** | **the last one can be undone** | 12 / 1,804 |
| DELETE | EXTRA | yes | 0 / 1,792 |
| DELETE | NORMAL | no, and the file can be damaged | 46 / 2,110 |
| TRUNCATE; PERSIST | FULL | yes | 0 / 1,793; 0 / 1,098 |
| DELETE | OFF | no, and the file can be damaged | 26,444 / 32,461 |

Why the default can lose a commit: the journal's deletion is not synced to the directory. After a power cut the journal can reappear, and SQLite rolls the commit back. The documentation says so under `EXTRA`.

**Implementation**: WAL and EXTRA, both read back, because neither failure raises an error.
```python
db = sqlite3.connect(path, timeout=30, isolation_level=None)               # None: you write BEGIN yourself
if db.execute("PRAGMA journal_mode = WAL").fetchone()[0] != "wal": raise OSError("no WAL on this file system")
db.execute("PRAGMA synchronous = EXTRA")                                    # an unknown word silently means NORMAL
if db.execute("PRAGMA synchronous").fetchone()[0] != 3: raise OSError("synchronous was not applied")
```
Start any transaction that will write with `BEGIN IMMEDIATE`. After a plain `BEGIN`, a read followed by a write can fail with `SQLITE_BUSY_SNAPSHOT`. Waiting does not help then; repeat the whole transaction.

**Trade-offs.** In WAL, readers do not block the writer, and a commit was four to five times faster in repeated runs (last one: 261 against 1,164 µs). WAL needs all processes on one machine and write access to the directory even for readers. DELETE with EXTRA leaves a single file between transactions and needs no shared memory. One writer at a time in either mode.

**Failure modes**
- Copying only the `.db` file: recent commits live in the `-wal` file. Use the backup API.
- Several processes creating the same new database: switching to WAL does not wait for the timeout (34 of 900 opens failed with "database is locked"). Retry it.
- Checking or creating tables inside a write transaction on every opening: readers then wait for writers. Look first, and lock only if the tables are missing.
- Python's default mode opens a transaction before `INSERT`, `UPDATE` and `DELETE`, not before `SELECT`, so read-then-write is unprotected.
- A reader that never finishes keeps the WAL from being reset, and it grows.

Example: [lost update](../EXAMPLES/lost-update/lost_update.py).
Sources: SQLite [WAL](https://www.sqlite.org/wal.html), [pragmas](https://www.sqlite.org/pragma.html), [atomic commit](https://www.sqlite.org/atomiccommit.html), [isolation](https://www.sqlite.org/isolation.html), [result codes](https://www.sqlite.org/rescode.html); [Python sqlite3](https://docs.python.org/3.12/library/sqlite3.html).
Related: [Persistent storage](persistent-storage.md), [concurrency control](concurrency-control.md), [storage structures](storage-structures.md), [no silent downgrade](../PATTERNS/no-silent-downgrade.md).
