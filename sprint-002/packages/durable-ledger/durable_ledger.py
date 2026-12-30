"""Append-only, hash-chained ledger stored in SQLite. Standard library only.

    with DurableLedger("ledger.db") as led:
        r = led.append({"event": "paid"}, key="invoice-17")

When append() returns, the entry is on stable storage (as far as the OS and drive
honour fsync). If it raises or the process dies, the entry is either wholly there
or wholly absent; retry with the same `key` to get exactly one copy either way.

Entries hash exactly as in chronicle-v2 (cathedral-verified/chronicle), so
export_jsonl() writes a file that Chronicle loads and verifies independently.
"""
from __future__ import annotations
import hashlib, json, os, sqlite3, time
from typing import Any, Callable, Iterable, Iterator, NamedTuple

__version__ = "0.2.0"
GENESIS_PREV = "0" * 64
APPLICATION_ID = 0x4C444752   # "LDGR"
SCHEMA_VERSION = 1
JOURNAL = ("WAL", "DELETE", "TRUNCATE", "PERSIST")
SYNCHRONOUS = ("OFF", "NORMAL", "FULL", "EXTRA")   # SQLite's numbering, 0 to 3

SCHEMA = f"""
CREATE TABLE entries(
  seq       INTEGER PRIMARY KEY,
  timestamp INTEGER NOT NULL,
  payload   TEXT NOT NULL,
  prev_hash TEXT NOT NULL,
  hash      TEXT NOT NULL,
  idem_key  TEXT UNIQUE
) STRICT;
CREATE TRIGGER entries_no_update BEFORE UPDATE ON entries
  BEGIN SELECT RAISE(ABORT, 'ledger is append-only'); END;
CREATE TRIGGER entries_no_delete BEFORE DELETE ON entries
  BEGIN SELECT RAISE(ABORT, 'ledger is append-only'); END;
-- Also stops INSERT OR REPLACE, which can delete a row without firing the DELETE trigger.
CREATE TRIGGER entries_only_append BEFORE INSERT ON entries
  WHEN NEW.seq IS NOT (SELECT coalesce(max(seq), -1) + 1 FROM entries)
    OR NEW.prev_hash IS NOT coalesce((SELECT hash FROM entries ORDER BY seq DESC LIMIT 1), '{GENESIS_PREV}')
    OR EXISTS (SELECT 1 FROM entries WHERE idem_key = NEW.idem_key)
  BEGIN SELECT RAISE(ABORT, 'entry does not extend the ledger'); END;
PRAGMA application_id = {APPLICATION_ID};
PRAGMA user_version = {SCHEMA_VERSION};
"""


class LedgerError(Exception): """Base class."""
class NotALedger(LedgerError): """The file is some other SQLite database, or another version."""
class LedgerCorrupt(LedgerError): """Stored entries do not verify."""
class KeyConflict(LedgerError): """The idempotency key was already used for a different payload."""


class Entry(NamedTuple):
    seq: int
    timestamp: int
    payload: Any
    prev_hash: str
    hash: str
    key: str | None = None


def canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def encode_payload(payload: Any) -> str:
    """Canonical text of a payload. Refuses what JSON cannot store unchanged; the one
    exception is a tuple, which comes back as a list."""
    if not isinstance(payload, dict):
        raise TypeError("payload must be a dict")
    text = canonical(payload)
    _require_string_keys(payload)
    if canonical(json.loads(text)) != text:                    # an emoji and its two halves escape alike
        raise TypeError("two keys of the payload become the same JSON text")
    return text


def _require_string_keys(value: Any) -> None:
    if isinstance(value, dict):
        for k, v in value.items():
            if not isinstance(k, str):
                raise TypeError(f"payload keys must be strings, got {k!r}")
            _require_string_keys(v)
    elif isinstance(value, (list, tuple)):
        for v in value:
            _require_string_keys(v)


def entry_hash(seq: int, timestamp: int, payload: Any, prev_hash: str) -> str:
    return hashlib.sha256(canonical({"index": seq, "timestamp": timestamp, "payload": payload,
                                     "prev_hash": prev_hash}).encode()).hexdigest()


class DurableLedger:
    def __init__(self, path: str | os.PathLike[str], *, journal: str = "WAL",
                 synchronous: str = "EXTRA", timeout: float = 30.0):
        """Open the ledger, creating it if the file does not exist. EXTRA is the only level
        that is durable in every journal mode; in WAL mode it is the same as FULL. The options
        exist so that tests can measure what weaker settings lose."""
        if journal not in JOURNAL:
            raise ValueError(f"journal must be one of {', '.join(JOURNAL)}")
        if synchronous not in SYNCHRONOUS:                     # SQLite would quietly use NORMAL
            raise ValueError(f"synchronous must be one of {', '.join(SYNCHRONOUS)}")
        self.db = sqlite3.connect(path, timeout=timeout, isolation_level=None)
        try:
            exists = self._identify()                          # writes nothing
            self._set_journal(journal, timeout)
            self.db.execute(f"PRAGMA synchronous={synchronous}")
            self.db.execute("PRAGMA fullfsync=1")              # macOS; no effect elsewhere
            if not exists:                                     # else a reader would wait for writers
                self._write(self._create)
        except BaseException:
            self.db.close()
            raise

    # -- opening ------------------------------------------------------------
    def _identify(self) -> bool:
        """True if this is a ledger, False if the database is empty, else NotALedger."""
        try:
            app, ver, objects = self.db.execute(
                "SELECT (SELECT application_id FROM pragma_application_id), "
                "(SELECT user_version FROM pragma_user_version), "
                "(SELECT count(*) FROM sqlite_master)").fetchone()
        except sqlite3.DatabaseError as e:
            if isinstance(e, sqlite3.OperationalError):
                raise                                          # locked, I/O: not a verdict
            raise NotALedger(str(e)) from e
        if (app, ver, objects) == (0, 0, 0):
            return False
        if (app, ver) != (APPLICATION_ID, SCHEMA_VERSION):
            raise NotALedger(f"application_id={app:#x} user_version={ver}")
        return True

    def _set_journal(self, journal: str, timeout: float) -> None:
        """SQLite does not wait its turn for this one statement when several processes open
        a new file together, so retry. It also reports a refusal (some file systems cannot
        do WAL) only through the return value; carrying on would lose the durability promise."""
        deadline = time.monotonic() + timeout
        while True:
            try:
                got = self.db.execute(f"PRAGMA journal_mode={journal}").fetchone()[0]
                break
            except sqlite3.OperationalError as e:
                if "locked" not in str(e) or time.monotonic() >= deadline:
                    raise
                time.sleep(0.005)
        if got.lower() != journal.lower():
            raise LedgerError(f"journal mode {journal} is not available here (got {got})")

    def _create(self) -> None:
        if not self._identify():                               # rechecked under the write lock
            for statement in _statements(SCHEMA):
                self.db.execute(statement)

    def _write(self, fn: Callable[[], Any]) -> Any:
        self.db.execute("BEGIN IMMEDIATE")                     # one writer at a time, others wait
        try:
            result = fn()
            self.db.execute("COMMIT")
            return result
        except BaseException:
            if self.db.in_transaction:
                self.db.execute("ROLLBACK")
            raise

    def close(self) -> None:
        self.db.close()

    def __enter__(self) -> DurableLedger: return self
    def __exit__(self, *exc: object) -> None: self.close()

    # -- writing ------------------------------------------------------------
    def append(self, payload: dict[str, Any], key: str | None = None, timestamp: int | None = None) -> Entry:
        return self.append_batch([(payload, key)], timestamp)[0]

    def append_batch(self, items: Iterable[tuple[dict[str, Any], str | None]],
                     timestamp: int | None = None) -> list[Entry]:
        """Append all (payload, key) pairs in one transaction, or none of them. A key that is
        already stored with the same payload returns the stored entry and adds nothing."""
        ts = time.time_ns() if timestamp is None else timestamp
        if type(ts) is not int:
            raise TypeError("timestamp must be integer nanoseconds since the Unix epoch")
        encoded = [(encode_payload(p), k) for p, k in items]
        if not all(k is None or isinstance(k, str) for _, k in encoded):
            raise TypeError("key must be a string or None")

        def run() -> list[Entry]:
            seq, prev = self._tip()
            out = []
            for text, key in encoded:
                old = key is not None and self.db.execute(
                    "SELECT * FROM entries WHERE idem_key=?", (key,)).fetchone()
                if old:
                    if old[2] != text:
                        raise KeyConflict(key)
                    out.append(_entry(old))
                    continue
                seq += 1
                payload = json.loads(text)
                digest = entry_hash(seq, ts, payload, prev)
                self.db.execute("INSERT INTO entries VALUES(?,?,?,?,?,?)",
                                (seq, ts, text, prev, digest, key))
                out.append(Entry(seq, ts, payload, prev, digest, key))
                prev = digest
            return out
        result: list[Entry] = self._write(run)
        return result

    # -- reading ------------------------------------------------------------
    def _tip(self) -> tuple[int, str]:
        return self.db.execute("SELECT seq, hash FROM entries ORDER BY seq DESC LIMIT 1"
                               ).fetchone() or (-1, GENESIS_PREV)

    def __len__(self) -> int:
        return self._tip()[0] + 1

    def __iter__(self) -> Iterator[Entry]:
        return (_entry(r) for r in self.db.execute("SELECT * FROM entries ORDER BY seq"))

    def anchor(self) -> dict[str, Any]:
        """Keep this somewhere the ledger's writers cannot change."""
        seq, head = self._tip()
        return {"count": seq + 1, "head": head}

    def verify(self, anchor: dict[str, Any] | None = None) -> dict[str, Any]:
        """Recompute the chain in one snapshot. With an anchor, also check that the
        anchored entries are an unchanged prefix. Returns the current anchor."""
        prev, n = GENESIS_PREV, 0
        if anchor is not None:
            _check_anchor(anchor)                              # an empty one must not pass as "none"
        try:
            for seq, ts, text, prev_hash, digest, _ in self.db.execute("SELECT * FROM entries ORDER BY seq"):
                try:
                    payload = json.loads(text)
                    good = canonical(payload) == text          # binds the stored text, not just its value
                except (ValueError, RecursionError):
                    good = False
                if not (good and seq == n and prev_hash == prev
                        and entry_hash(seq, ts, payload, prev) == digest):
                    raise LedgerCorrupt(f"entry {n} does not verify")
                prev, n = digest, n + 1
                if anchor is not None and n == anchor["count"] and prev != anchor["head"]:
                    raise LedgerCorrupt(f"entries 0..{n - 1} differ from the anchor")
        except sqlite3.DatabaseError as e:
            if isinstance(e, sqlite3.OperationalError):
                raise
            raise LedgerCorrupt(str(e)) from e
        if anchor is not None and n < anchor["count"]:
            raise LedgerCorrupt(f"{n} entries, but {anchor['count']} were anchored")
        return {"count": n, "head": prev}

    def export_jsonl(self, path: str) -> None:
        """Write the entries in chronicle-v2 format (idempotency keys are not part of it)."""
        with open(path, "x", encoding="utf-8") as f:
            for e in self:
                f.write(json.dumps({"index": e.seq, "timestamp": e.timestamp, "payload": e.payload,
                                    "prev_hash": e.prev_hash, "hash": e.hash}) + "\n")


def _check_anchor(anchor: Any) -> None:
    count, head = (anchor.get("count"), anchor.get("head")) if isinstance(anchor, dict) else (None, None)
    if type(count) is not int or count < 0 or type(head) is not str or (count == 0 and head != GENESIS_PREV):
        raise ValueError("anchor is malformed: expected the dict returned by anchor() or verify()")


def _entry(row: tuple[Any, ...]) -> Entry:
    return Entry(row[0], row[1], json.loads(row[2]), *row[3:])


def _statements(script: str) -> Iterator[str]:
    buf = ""
    for line in script.splitlines(keepends=True):
        buf += line
        if sqlite3.complete_statement(buf):
            yield buf
            buf = ""
