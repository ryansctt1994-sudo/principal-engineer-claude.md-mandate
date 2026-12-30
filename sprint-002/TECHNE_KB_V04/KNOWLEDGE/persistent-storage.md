# Persistent storage: what "saved" means
When to load: code that writes state others rely on; reviewing a save, log, ledger or checkpoint; "the file was empty after a power cut".
Standing: established operating-system behavior. The table was exercised locally in simulated crashes on Linux; no real power cut.

**Principle.** `write()` hands data to the operating system. Only a successful `fsync` makes it certain, and only for the contents of that one file. A new, renamed or deleted *name* is certain only after `fsync` on its directory. Until then a power cut may keep any part of the later changes, in any order. Killing the process does not test this, because the operating system still writes out its cache.

**Applies** to anything reported as saved: receipts, ledgers, queues, checkpoints. Skip it for caches and data that can be rebuilt. The cost is time: a small append with `fsync` took 207 µs at the median and 781 µs at the 99th percentile on our container disk.

| Way to replace a file | Can be left torn | Can be lost after returning |
|---|---|---|
| overwrite in place, `fsync` | yes | no |
| write temp file, rename, no sync | yes | yes |
| write temp file, `fsync` it, rename | no | yes |
| write temp file, `fsync` it, rename, `fsync` the directory | no | no |

**Implementation**
1. Small file: the last row. Keep the temp file in the same directory; a rename cannot cross file systems.
2. Growing record: [durable append](../PATTERNS/durable-append.md).
3. Several things that must change together, lookups by key, or many writers: use a [transactional store](database-transactions.md) instead of inventing one.
4. Report success only after the last sync.

**Trade-offs.** Syncing each record is the slow part; one sync per batch is far cheaper (24 against 261 µs per record in our ledger) but the whole batch waits.

**Failure modes**
- *Forgotten directory.* All three projects we reviewed had a name whose sync was missing: a new ledger file, a deleted SQLite journal, stored objects.
- *Retrying a failed `fsync`.* On ext4, XFS and Btrfs the pages count as clean after a failure, so a second `fsync` succeeds without writing them. Treat the data as not saved and rebuild it from its source.
- *Reading back as a check.* The read comes from the cache.
- *macOS.* `fsync` does not empty the drive's own cache; `fcntl(F_FULLFSYNC)` does. Not tested here.
- *A drive that ignores flushes.* Software cannot detect it.

Example: [crash states](../EXAMPLES/crash-states/crash_states.py) lists every state a crash can leave for the four rows above.
Sources: [fsync(2)](https://www.man7.org/linux/man-pages/man2/fsync.2.html), [Pillai et al., OSDI 2014](https://www.usenix.org/conference/osdi14/technical-sessions/presentation/pillai), [Rebello et al., ATC 2020](https://www.usenix.org/conference/atc20/presentation/rebello), [Apple fsync(2)](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/fsync.2.html).
Related: [Durable state skill](../SKILLS/durable-state/SKILL.md), [crash-state enumeration](../PATTERNS/crash-state-enumeration.md), [durability repairs](../EXPERIENCE/durability-repairs.md).
