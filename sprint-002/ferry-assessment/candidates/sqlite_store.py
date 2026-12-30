"""FERRY ledger with entries and objects in one SQLite database, `.provenance/ledger.db`.

Entries are byte-for-byte the lines FERRY v0.5 would write, so export_files() produces a
directory that the unmodified v0.5 tools verify, anchor and package. Trust policy and keys
stay in files. Settings (WAL, synchronous=FULL) are the ones the crash simulator found safe."""
import contextlib, json, sqlite3, time
from pathlib import Path
import provenance_ledger as pl
from common import LedgerDamaged, LedgerError, SafeTrust, atomic_write, make_dirs, sha256_bytes, strict_entry

SCHEMA = ["""CREATE TABLE entries(seq INTEGER PRIMARY KEY, path TEXT, body TEXT NOT NULL, idem_key TEXT UNIQUE) STRICT""",
    "CREATE INDEX entries_path ON entries(path, seq)",
    "CREATE TABLE objects(digest TEXT PRIMARY KEY, data BLOB NOT NULL) STRICT",
    "CREATE TRIGGER no_update BEFORE UPDATE ON entries BEGIN SELECT RAISE(ABORT, 'ledger is append-only'); END",
    "CREATE TRIGGER no_delete BEFORE DELETE ON entries BEGIN SELECT RAISE(ABORT, 'ledger is append-only'); END",
    """CREATE TRIGGER only_append BEFORE INSERT ON entries WHEN NEW.seq IS NOT (SELECT coalesce(max(seq), 0) + 1 FROM entries)
       OR EXISTS (SELECT 1 FROM entries WHERE idem_key = NEW.idem_key)
       BEGIN SELECT RAISE(ABORT, 'entry does not extend the ledger'); END""",
    "PRAGMA application_id = 0x46455259", "PRAGMA user_version = 1"]                       # "FERY"

class SqliteLedger(SafeTrust):
    def __init__(self, root, human="Ryan", timeout=60.0):
        super().__init__(root, human); self.db_file = self.dir / "ledger.db"; self._timeout = timeout; self._db = None; self._key = None

    @property
    def db(self):
        if self._db is None:
            if not self.dir.is_dir(): make_dirs(self.dir)
            db = sqlite3.connect(self.db_file, timeout=self._timeout, isolation_level=None)
            try:
                self._use_wal(db)
                for p in ("synchronous=FULL", "fullfsync=1", "secure_delete=ON"): db.execute("PRAGMA " + p)
                if not db.execute("SELECT count(*) FROM sqlite_master").fetchone()[0]:
                    db.execute("BEGIN IMMEDIATE")
                    if not db.execute("SELECT count(*) FROM sqlite_master").fetchone()[0]:
                        for s in SCHEMA: db.execute(s)
                    db.execute("COMMIT")
                if db.execute("PRAGMA application_id").fetchone()[0] != 0x46455259: raise LedgerDamaged("ledger.db is not a FERRY database")
            except BaseException: db.close(); raise
            self._db = db
        return self._db

    def _use_wal(self, db):
        """SQLite does not queue for this statement when processes open a new file together, and
        reports a file system that cannot do WAL only through the return value."""
        end = time.monotonic() + self._timeout
        while True:
            try: mode = db.execute("PRAGMA journal_mode=WAL").fetchone()[0]; break
            except sqlite3.OperationalError as e:
                if "locked" not in str(e) or time.monotonic() >= end: raise
                time.sleep(.005)
        if mode != "wal": raise LedgerError(f"WAL is not available here (got {mode})")

    def close(self):
        if self._db is not None: self._db.close(); self._db = None

    @contextlib.contextmanager
    def _transaction(self):
        if self.db.in_transaction: yield; return
        self.db.execute("BEGIN IMMEDIATE")
        try: yield; self.db.execute("COMMIT")
        except BaseException:
            if self.db.in_transaction: self.db.execute("ROLLBACK")
            raise

    def _save_trust(self, *a, **k):                           # the write lock also orders policy changes
        with self._transaction(): super()._save_trust(*a, **k)
    def trust_sign(self, *a, **k):
        with self._transaction(): return super().trust_sign(*a, **k)

    # -- the storage methods v0.5 calls -----------------------------------------
    def _ensure(self):
        if not self.dir.is_dir(): make_dirs(self.dir)
    def entries(self): return [strict_entry(b) for b, in self.db.execute("SELECT body FROM entries ORDER BY seq")]
    def _last_for(self, relpath):
        r = self.db.execute("SELECT body FROM entries WHERE path=? ORDER BY seq DESC LIMIT 1", (relpath,)).fetchone()
        return strict_entry(r[0]) if r else None
    def _store_object(self, data):
        d = sha256_bytes(data); self.db.execute("INSERT OR REPLACE INTO objects VALUES(?,?)", (d, data)); return d
    def _object(self, digest):
        r = self.db.execute("SELECT data FROM objects WHERE digest=?", (digest,)).fetchone(); return r and r[0]
    def _object_text(self, digest):
        data = self._object(digest); return None if data is None else data.decode("utf-8", errors="replace")

    def _append(self, entry, signer=None):
        with self._transaction():
            self._check_can_append(entry.get("origin", ""), signer)
            signer, seed = self._resolve_signer(entry.get("origin", ""), signer); cfg = self.trust()
            head = self.db.execute("SELECT seq, body FROM entries ORDER BY seq DESC LIMIT 1").fetchone()
            entry.update(signer=signer, trust_policy_version=cfg.get("policy_version", 1),
                         trust_policy_hash=self._policy_hash(cfg) if self.trust_file.exists() else None,
                         seq=head[0] + 1 if head else 1, prev_hash=strict_entry(head[1])["entry_hash"] if head else "GENESIS")
            entry["entry_hash"] = pl.entry_hash(entry)
            if seed is not None:
                entry["signer_pub"] = pl.ed25519_pure.public_key(seed).hex()
                entry["signature"] = pl.ed25519_pure.sign(seed, bytes.fromhex(entry["entry_hash"])).hex()
            self.db.execute("INSERT INTO entries VALUES(?,?,?,?)", (entry["seq"], entry["path"], json.dumps(entry, sort_keys=True), self._key))
            return entry

    def record(self, path, *a, key=None, **k):
        """As v0.5, plus an optional key: repeating a key returns the entry it already made."""
        with self._transaction():
            if key is not None:
                r = self.db.execute("SELECT body FROM entries WHERE idem_key=?", (key,)).fetchone()
                if r:
                    e = strict_entry(r[0])
                    if e["content_sha256"] != sha256_bytes(Path(path).read_bytes()): raise LedgerError(f"KEY_CONFLICT: {key!r} was used for other content")
                    return e
            self._key = key
            try: return super().record(path, *a, **k)
            finally: self._key = None

    def verify(self):
        problems, prev, purged, content = [], "GENESIS", set(), []
        self.db.execute("BEGIN")                              # one snapshot
        try:
            for n, (seq, path, body) in enumerate(self.db.execute("SELECT seq, path, body FROM entries ORDER BY seq"), 1):
                try: e = strict_entry(body)
                except LedgerDamaged as x: problems.append(f"seq {seq}: {x}"); prev = None; continue
                if (seq, e.get("seq"), e.get("path")) != (n, n, path) or json.dumps(e, sort_keys=True) != body: problems.append(f"seq {seq}: row does not match its entry")
                if e.get("prev_hash") != prev: problems.append(f"seq {seq}: prev_hash link broken")
                if pl.entry_hash(e) != e["entry_hash"]: problems.append(f"seq {seq}: entry_hash mismatch (tampered entry)")
                prev = e["entry_hash"]; purged.update(e.get("purged_objects", [])); content.append((seq, e.get("content_sha256")))
            for seq, d in content:
                if d and d not in purged:
                    data = self._object(d)
                    if data is None: problems.append(f"seq {seq}: object {d[:12]} missing")
                    elif sha256_bytes(data) != d: problems.append(f"seq {seq}: object {d[:12]} content tampered")
        finally: self.db.execute("COMMIT")
        return problems

    def forget_line(self, path, needle, origin, when=None):
        def holders(n): return [d for d, in self.db.execute("SELECT digest FROM objects WHERE instr(data, ?) ORDER BY digest", (n,))]
        def append(e, data):
            with self._transaction():                         # tombstone and purge are one step
                self.db.executemany("DELETE FROM objects WHERE digest=?", [(d,) for d in e["purged_objects"]])
                self._store_object(data); return self._append(e, signer=origin)
        def purge(_): self.db.execute("PRAGMA wal_checkpoint(TRUNCATE)")   # the log still held the old pages
        return self._forget(path, needle, origin, when, holders, purge, append)

    # -- v0.5 files in and out ----------------------------------------------------
    def export_files(self, dest):
        """Write a v0.5 `.provenance` directory (no private keys) that v0.5 can read."""
        dest = Path(dest) / ".provenance"; make_dirs(dest / "objects")
        self.db.execute("BEGIN")
        try:
            atomic_write(dest / "ledger.jsonl", "".join(b + "\n" for b, in self.db.execute("SELECT body FROM entries ORDER BY seq")).encode())
            for d, data in self.db.execute("SELECT digest, data FROM objects"): atomic_write(dest / "objects" / d, data)
        finally: self.db.execute("COMMIT")
        for f in [self.trust_file, self.pub_file, *self.keys_dir.glob("*.pub"), *(self.dir / "trust-history").glob("*.json")]:
            if f.exists() and dest != self.dir: make_dirs((dest / f.relative_to(self.dir)).parent); atomic_write(dest / f.relative_to(self.dir), f.read_bytes())

    def import_files(self):
        """Load an existing v0.5 ledger found in this root into an empty database. The files stay."""
        with self._transaction():
            if self.db.execute("SELECT 1 FROM entries").fetchone(): raise LedgerError("database already has entries")
            for n, line in enumerate((x for x in self.file.read_text(encoding="utf-8").split("\n") if x), 1):
                self.db.execute("INSERT INTO entries VALUES(?,?,?,NULL)", (n, strict_entry(line).get("path"), line))
            for o in sorted(self.objects.iterdir()): self.db.execute("INSERT INTO objects VALUES(?,?)", (o.name, o.read_bytes()))
        problems = self.verify()
        return problems
