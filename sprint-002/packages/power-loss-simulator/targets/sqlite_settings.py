"""Plain sqlite3 under every journal mode and sync level that people use. Which settings keep a
commit that has returned? Needs nothing but Python's own sqlite3 module."""
import sqlite3
from crashsim import Spec

class Db:
    def __init__(self, d, journal, sync):
        self.db = sqlite3.connect(d + "/db", isolation_level=None)
        if journal: assert self.db.execute(f"PRAGMA journal_mode={journal}").fetchone()[0] == journal.lower()
        if sync: self.db.execute(f"PRAGMA synchronous={sync}")
        self.db.execute("CREATE TABLE IF NOT EXISTS t(id INTEGER PRIMARY KEY, x, pad)")
    def step(self, xs):
        self.db.execute("BEGIN IMMEDIATE")
        self.db.executemany("INSERT INTO t(x, pad) VALUES(?, ?)", [(x, "p" * (3000 if x % 4 == 2 else 40)) for x in xs]); self.db.execute("COMMIT")
    def read(self):
        assert (r := self.db.execute("PRAGMA integrity_check").fetchall()) == [("ok",)], r
        return [x for x, in self.db.execute("SELECT x FROM t ORDER BY id")]
    def close(self): self.db.close()

STEPS = [[0], [1], [2], [3, 4, 5], [6], [7]]
VERDICTS = {("WAL", "NORMAL"): "unsafe", ("WAL", "FULL"): "safe", ("WAL", "EXTRA"): "safe", ("DELETE", "NORMAL"): "unsafe", ("DELETE", "FULL"): "unsafe", ("DELETE", "EXTRA"): "safe",
            ("TRUNCATE", "FULL"): "safe", ("PERSIST", "FULL"): "safe", ("DELETE", "OFF"): "unsafe"}
TARGETS = {f"SQLite {j}, {s}": Spec(lambda d, j=j, s=s: Db(d, j, s), STEPS, [99], expect=x) for (j, s), x in VERDICTS.items()}
TARGETS["SQLite, plain sqlite3.connect()"] = Spec(lambda d: Db(d, "", ""), STEPS, [99], expect="unsafe")
