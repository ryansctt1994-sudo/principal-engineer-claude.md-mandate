# Crash-state enumeration

**Problem class.** Code that promises "saved" must keep that promise after a power cut. Killing the process does not test this: the operating system still writes out its cache.

**Principle.** Only data that was synced is certain to survive. Data written later may survive in any part. So record the real file operations, build the disk states each crash point allows, and run recovery on every one.

**Use it when** a program calls `fsync`, renames files into place, or keeps a log or database that others rely on. Skip it for caches and data that can be rebuilt.

**Procedure**
1. Run a short, fixed workload. Log every write, truncate, create, delete and sync, and mark each point where the program reports success.
2. After each operation, build states: everything synced, plus some of what was not. Include all of it, none, a prefix, a random subset, and each single sector missing.
3. Treat file names separately. A created or deleted name is certain only after its *directory* is synced.
4. Open each state with the real recovery code. Check that it opens, holds everything reported as saved, holds no partial batch, and accepts new data.
5. Add negative controls: settings known to be unsafe must fail. If they pass, the simulator is broken.

**Trade-offs.** It finds rare ordering faults in seconds, without hardware. It is only as good as its fault model, and a longer workload multiplies the states.

**Limits.** It does not cover drives that ignore flushes, bit rot, or memory-mapped writes unless they are logged too.

**Example.** `eng-002-durable-ledger/crashsim/`. It showed, without being told, that SQLite in DELETE mode with `synchronous=FULL` can undo a finished commit.

**Related.** Durable append (`durable-append.md`), fault injection, model checking.

**Sources.** Pillai et al., [All File Systems Are Not Created Equal](https://www.usenix.org/conference/osdi14/technical-sessions/presentation/pillai), OSDI 2014 (the ALICE tool). SQLite, [PRAGMA synchronous](https://www.sqlite.org/pragma.html#pragma_synchronous).
