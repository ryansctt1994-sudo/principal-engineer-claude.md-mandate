# Crash-state enumeration
When to load: testing any code that promises "saved"; reviewing a claim of crash safety.
Standing: published method (ALICE, CrashMonkey); a small version was built and exercised locally on eight toy programs with known answers and on the stores of four projects.

**Principle.** Only synced data is certain to survive. So record a program's file operations, build every disk state that a power cut could leave after each of them, and run the real recovery code on each state.

**Use it** when a program calls `fsync`, renames files into place, or keeps a log or database that others rely on. Skip it for caches.

**Steps**
1. Run a short, fixed workload. Log every write, truncate, create, rename, delete and sync, and the moments when the program reports success.
2. After each operation build states: everything synced, plus some of the rest. Include all of it, none, a prefix, random subsets, and each single sector missing.
3. Treat names apart from contents: a created, renamed or deleted name is certain only after its directory is synced.
4. Open each state with the real code. It must open, hold everything reported as saved, hold no half batch, and accept new data.
5. Prove that the simulator can see: settings known to be unsafe must fail, and files rebuilt from the log must equal the real ones ([test the test](test-the-test.md)).

**What it found that ordinary tests did not**: SQLite's default settings can undo a finished commit (12 of 1,804 states); three OMNIS stores with that fault, whose own test suite passes.

**Trade-offs.** Seconds to minutes, no hardware, repeatable. The number of states grows with the workload, so keep it to a few steps. It is as good as its model of the disk.

**Limits.** Not covered: drives that ignore flushes, bit rot, and writes the log misses, such as memory maps.

Sources: [Pillai et al., OSDI 2014](https://www.usenix.org/conference/osdi14/technical-sessions/presentation/pillai) (60 vulnerabilities in 11 applications), [Mohan et al., OSDI 2018](https://www.usenix.org/conference/osdi18/presentation/mohan).
Related: [Persistent storage](../KNOWLEDGE/persistent-storage.md), [crash states example](../EXAMPLES/crash-states/crash_states.py), [model checking](../KNOWLEDGE/invariants-and-model-checking.md).
