# Power-loss simulator (crashsim 0.2.0)

Finds data that a program loses in a power cut, without cutting any power. It records the program's real file operations, rebuilds the disk states a crash could leave after each one, and opens every state with the program's own code.

```bash
python3 crashsim.py targets/toys.py              # eight tiny schemes with known verdicts, 2 s
python3 crashsim.py targets/sqlite_settings.py   # which SQLite settings keep a commit, 10 s
```

Needs Linux, glibc, gcc and Python 3.10+. No Python packages. Run it from this folder; there is no `pip install`.

## Test your own code

```python
# my_target.py
from crashsim import Spec

class Target:
    def __init__(self, directory): ...   # open or create your store here
    def step(self, x): ...               # do one unit of work; returning means "it is saved"
    def read(self): ...                  # return the contents; raise if they do not verify
    def close(self): ...

TARGETS = {"my store": Spec(Target, steps=[[1], [2], [3]], extra=[4])}
```

`python3 crashsim.py my_target.py` checks each state four ways:

| Check | Fails when |
|---|---|
| `opens` | the store does not open or does not verify |
| `durable` | a step that had returned is missing |
| `atomic` | the contents match no whole number of steps |
| `writable` | one more step does not work, or does not survive a reopen |

Contents are compared with all the steps so far joined into one list; pass `model=` for another shape. Mark a scheme that must fail with `expect="unsafe"`. **Include one**: it shows that the simulator can see a loss in your kind of code. The exit status is 0 only if every verdict is as expected.

## Which SQLite settings keep a commit

Six transactions in each run, 40 samples per operation (`results/sqlite_settings.txt`).

| Journal mode, `synchronous` | States | Failed | |
|---|---:|---:|---|
| WAL, `FULL` or `EXTRA` | 1,254 each | 0 | safe |
| DELETE, `EXTRA` | 1,792 | 0 | safe |
| TRUNCATE, `FULL` | 1,793 | 0 | safe |
| PERSIST, `FULL` | 1,098 | 0 | safe |
| **DELETE, `FULL`: plain `sqlite3.connect()`** | 1,804 | **12** | can undo the last commit |
| DELETE, `NORMAL` | 2,110 | 46 | can also damage the file |
| WAL, `NORMAL` | 2,196 | 1,296 | loses recent commits, stays consistent |
| DELETE, `OFF` | 32,461 | 26,444 | control |

With DELETE and `FULL`, SQLite commits by deleting its journal and does not sync that deletion. If the power fails then, the journal comes back and undoes the commit. [SQLite documents this](https://www.sqlite.org/pragma.html#pragma_synchronous) and offers `EXTRA` for it.

## Fault models

- `ordered`: each file keeps a prefix of its unsynced writes, the last one possibly cut at a 512-byte sector.
- `reorder`: any subset of unsynced sectors. POSIX allows it; it is harsher than ext4's defaults.
- A name (create, rename, unlink, mkdir) becomes durable only when its own directory is synced. Until then a crash keeps the first few pending name changes.

## Limits

- **A pass is not a proof.** States are sampled when there are too many (`--seeds`), and only your steps are explored.
- Not modelled: drives that ignore flushes, bit rot, junk in unwritten sectors, a second crash during recovery, several processes at once.
- The workload must be single-threaded.
- Writes through `mmap`, `writev`, `sendfile` or a statically linked program are not logged. The simulator compares the files it rebuilds with the real ones and stops if they differ, so this cannot give a false "safe". The exception is SQLite's `-shm` file, which SQLite rebuilds on opening.
- `sync()`, `syncfs()` and `sync_file_range()` are not logged either. Code that relies on them is reported as losing data.
- Not compared with real power cuts. The evidence is the eight toy schemes, and SQLite's documented behaviour, which it reproduces.

## Files

`crashsim.py` the simulator · `iotrace.c` the tracer · `targets/` examples · `test_crashsim.py` 12 tests, 3 s · `results/` raw output, Python 3.13.18, SQLite 3.55.0, Linux 6.18. Sampling uses a fixed seed, so results repeat exactly for the same SQLite and Python versions.

Prior work with the same idea: ALICE ([Pillai et al., OSDI 2014](https://www.usenix.org/conference/osdi14/technical-sessions/presentation/pillai)) and CrashMonkey ([Mohan et al., OSDI 2018](https://www.usenix.org/conference/osdi18/presentation/mohan)).

No licence has been chosen yet; that is the owner's decision.
