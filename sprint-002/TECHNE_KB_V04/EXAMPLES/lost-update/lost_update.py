"""Two workers each add 1 to a counter, interleaved the unlucky way: A reads, B reads, A writes, B writes.
Four ways to write it, on SQLite in WAL mode. Standard library, no threads, so the schedule is exact.
Run: python3 lost_update.py"""
import os, sqlite3, tempfile

def read(db): return db.execute("SELECT n FROM counter").fetchone()[0]
def no_transaction(db):
    n = read(db); yield
    db.execute("UPDATE counter SET n = ?", (n + 1,))
def begin(db):
    db.execute("BEGIN"); n = read(db); yield
    db.execute("UPDATE counter SET n = ?", (n + 1,)); db.execute("COMMIT")
def begin_immediate(db):
    db.execute("BEGIN IMMEDIATE"); n = read(db); yield              # takes the write lock before reading
    db.execute("UPDATE counter SET n = ?", (n + 1,)); db.execute("COMMIT")
def compare_and_set(db):
    while True:
        n = read(db); yield
        if db.execute("UPDATE counter SET n = ? WHERE n = ?", (n + 1, n)).rowcount: return
WAYS = (no_transaction, begin, begin_immediate, compare_and_set)

def run(way):
    """(final count, what the workers were told). A worker that gets an error starts over on its next turn."""
    with tempfile.TemporaryDirectory() as d:
        dbs = [sqlite3.connect(os.path.join(d, "c.db"), isolation_level=None, timeout=0) for _ in "AB"]; told = []
        dbs[0].execute("PRAGMA journal_mode = WAL"); dbs[0].execute("CREATE TABLE counter (n)"); dbs[0].execute("INSERT INTO counter VALUES (0)")
        work = [way(db) for db in dbs]; done = [False, False]
        while not all(done):
            for i, db in enumerate(dbs):
                if done[i]: continue
                try: next(work[i])
                except StopIteration: done[i] = True
                except sqlite3.OperationalError as e:
                    told.append(getattr(e, "sqlite_errorname", str(e))); work[i] = way(db)
                    if db.in_transaction: db.execute("ROLLBACK")
        total = read(dbs[0])
        for db in dbs: db.close()
        return total, told

if __name__ == "__main__":
    print(f"{'':18}{'count':>6}   what B was told")
    for way in WAYS: n, told = run(way); print(f"{way.__name__:18}{n:6}   {', '.join(told) or 'nothing'}")
