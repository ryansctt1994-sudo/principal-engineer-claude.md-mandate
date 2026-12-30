# OMNIS durability correction

A patch for `foundation/build-001` of `github.com/ryansctt1994-sudo/OMNIS`, commit `61879b9a026017372bd2e5c4c5caa50885b4c67c`.

**The problem.** All three OMNIS stores open SQLite with its defaults. Those commit by deleting a journal file without syncing the deletion. If the power fails just then, the journal comes back and undoes a commit that had already returned. The database stays consistent; the newest record is gone.

**The fix.** `PRAGMA synchronous=EXTRA` on each connection that writes: `omnis.Ledger` (used by `LedgerV2`), `evidence.Stage` and `reaudit.Journal`. Three lines, plus a test.

**This replaces the patch from sprint 1**, which covered only `omnis.py` and missed the other two stores.

| Simulated power loss | As published | Patched |
|---|---:|---:|
| `omnis` / `ledger_v2` | 12 of 3,356 states lose a finished commit | 0 of 3,344 |
| `evidence.Stage` | 12 of 3,360 | 0 of 3,348 |
| `reaudit.Journal` | 16 of 4,033 | 0 of 4,017 |

| Other checks | As published | Patched |
|---|---|---|
| OMNIS suite | 204 run, 17 skipped, 0 failed | 205 run, 17 skipped, 0 failed |
| New test `test_durability.py` | fails for all four classes | passes |
| Commit time, median of four runs | 1.2 to 1.6 ms | 1.3 to 1.5 ms |

The 17 skipped tests need isolation tools that this container lacks; they are skipped with and without the patch.

## Compatibility

- No change to the file format, the API or stored data. Old and new code can share a database, but each connection sets its own level: an unpatched writer can still lose its own last commit.
- SQLite 3.12 or later. OMNIS already needs Python 3.10, which is newer.
- The code digest that PRAXIS-002 pins covers `praxis.py`, `execution.py`, `governor.py` and `research.py`. The patch touches none of them and the digest is unchanged.
- It applies to `foundation/build-001` and eleven other branches. It conflicts on `ccr-77f80940-w53vza`, `chatgpt/chronicle-001` and `research/praxis-convergence-001`; add the three lines there by hand.

## Reproduce

```bash
./reproduce.sh                 # clones OMNIS from GitHub
./reproduce.sh /path/to/OMNIS  # or uses a local clone, which it only reads
```

It checks out the commit, runs the suite, applies the patch, runs the suite again, and runs the simulation if `../power-loss-simulator` is there. It needs `pydantic==2.13.5`, as OMNIS does.

## Known limits

- `praxis.ResultsLog` syncs its file but never the directory that holds it, so a power cut soon after the first write could remove the whole log. Not changed here: `praxis.py` is covered by the pinned digest.
- Simulated on Linux only. No real power cut was tested.

Licence: MIT, as OMNIS (`LICENSE`).
