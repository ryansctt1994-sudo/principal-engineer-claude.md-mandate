# Concurrency control
When to load: more than one process, thread or agent can change the same state; "entries go missing when two scripts run".
Standing: established theory; the lost update, the unlocked repair and the opening race were reproduced locally.

**Principle.** A decision based on something you read holds only while that stays true. Either stop others from changing it, or check at the moment of writing that nobody did.

| Method | How | Good when | Cost |
|---|---|---|---|
| Lock | lock, read, decide, write, unlock | writers often collide; the work is short | waiting |
| Optimistic | remember what you read, write only if it is unchanged, else start over | collisions are rare | repeated work |
| One statement | `UPDATE c SET n = n + 1` | the new value follows from the old | simple updates only |
| Snapshot isolation | each transaction sees one frozen state | many readers | allows *write skew*: two transactions each read what the other changes, and both commit |

Two workers each add 1, both having read 0 (from the example):

| Written as | Final count | What the second worker sees |
|---|---:|---|
| read, then write | **1** | nothing |
| the same inside `BEGIN` | 2 | `SQLITE_BUSY_SNAPSHOT`, starts over |
| the same inside `BEGIN IMMEDIATE` | 2 | waits its turn |
| `UPDATE … WHERE n = <what I read>` | 2 | no row changed, reads again |

**Implementation**
1. Name the state and everyone who writes it, including repair tools and other versions of the program.
2. Take the lock *before* the read that the decision depends on.
3. Keep slow work, such as network calls and model calls, outside the lock.
4. Test with real processes: several writers killed at random, then check that nothing acknowledged is missing or doubled.

**Failure modes**
- **A reader that repairs is a writer.** Chronicle cut half-written lines while opening, without a lock. It could not tell a crash from a writer at work, and lost finished entries in 88 of 133 rounds. With the lock: 0 of 83.
- Creating the store is also a race; see [transactions](database-transactions.md).
- `flock` is advisory: a program that does not ask is not stopped, so one old version breaks the scheme. The lock belongs to the open file, and copies made by `dup` or `fork` share it.
- Locking a file that is later replaced by rename: others then lock a different file. Use a separate lock file that is never replaced.

Example: [lost update](../EXAMPLES/lost-update/lost_update.py).
Sources: [Kung and Robinson, 1981](https://doi.org/10.1145/319566.319567) (optimistic), [Berenson et al., 1995](https://arxiv.org/abs/cs/0701157) (anomalies, snapshot isolation), [flock(2)](https://man7.org/linux/man-pages/man2/flock.2.html), [SQLite isolation](https://www.sqlite.org/isolation.html).
Related: [Durability repairs](../EXPERIENCE/durability-repairs.md), [distributed fundamentals](distributed-fundamentals.md), [model checking](invariants-and-model-checking.md).
