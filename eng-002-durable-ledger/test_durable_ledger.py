"""python3 -m unittest -v   (set CHRONICLE_DIR to also cross-check with chronicle.py)"""
import os, pathlib, random, sqlite3, sys, tempfile, threading, unittest
import durable_ledger as M
from durable_ledger import DurableLedger, KeyConflict, LedgerCorrupt, NotALedger

class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        self.dir = t.name; self.path = os.path.join(t.name, "l.db")
    def open(self, **k):
        l = DurableLedger(self.path, **k); self.addCleanup(l.close); return l
    def tamper(self, sql, *args):
        """Edit the file as someone with write access would: drop the triggers first."""
        db = sqlite3.connect(self.path)
        for (n,) in db.execute("SELECT name FROM sqlite_master WHERE type='trigger'").fetchall():
            db.execute(f"DROP TRIGGER {n}")
        db.execute(sql, args); db.commit(); db.close()

class Append(Base):
    def test_reopen_preserves_entries(self):
        l = self.open(); a = [l.append({"n": i, "t": "é\u2028\x00"}) for i in range(5)]; l.close()
        l = self.open(); self.assertEqual(list(l), a); self.assertEqual(l.verify(), {"count": 5, "head": a[-1].hash})
        self.assertEqual(len(l), 5)
    def test_empty(self):
        self.assertEqual(self.open().verify(), {"count": 0, "head": M.GENESIS_PREV})
    def test_batch_is_all_or_nothing(self):
        l = self.open(); l.append({"n": 0}, "k")
        with self.assertRaises(KeyConflict): l.append_batch([({"n": 1}, None), ({"n": 2}, "k")])
        self.assertEqual(len(l), 1); l.append({"n": 3}); self.assertEqual(l.verify()["count"], 2)
    def test_batch_chains_its_entries(self):
        l = self.open(); a, b, c = l.append_batch([({"n": i}, None) for i in range(3)])
        self.assertEqual((a.seq, b.seq, c.seq, b.prev_hash, c.prev_hash), (0, 1, 2, a.hash, b.hash)); l.verify()
    def test_refuses_payloads_that_change_in_json(self):
        l = self.open()
        for bad in ({2: "a", 10: "b"}, {"x": {2: 1, 10: 1}}, [1], "s", {"x": {1}}):
            with self.assertRaises(TypeError): l.append(bad)
        with self.assertRaises(ValueError): l.append({"x": float("nan")})
        with self.assertRaises(TypeError): l.append({}, timestamp=1.5)
        self.assertEqual(len(l), 0)
    def test_result_is_a_copy(self):
        l = self.open(); p = {"a": [1]}; e = l.append(p); p["a"].append(2)
        self.assertEqual(e.payload, {"a": [1]}); l.verify()

class Idempotency(Base):
    def test_retry_returns_the_original(self):
        l = self.open(); a = l.append({"n": 1}, "k"); l.append({"n": 2})
        self.assertEqual(l.append({"n": 1}, "k"), a); self.assertEqual(len(l), 2)
    def test_same_key_other_payload(self):
        l = self.open(); l.append({"n": 1}, "k")
        with self.assertRaises(KeyConflict): l.append({"n": 2}, "k")
    def test_duplicate_within_a_batch(self):
        a, b = self.open().append_batch([({"n": 1}, "k"), ({"n": 1}, "k")]); self.assertEqual(a, b)

class Guards(Base):
    def test_sql_cannot_rewrite_history(self):
        l = self.open(); a = l.append({"n": 0}, "k"); l.append({"n": 1}); h = l.anchor()["head"]
        for recursive in (0, 1):
            l.db.execute(f"PRAGMA recursive_triggers={recursive}")
            for sql in ("UPDATE entries SET payload='{}'", "DELETE FROM entries",
                        f"INSERT OR REPLACE INTO entries VALUES(0,0,'{{}}','{M.GENESIS_PREV}','x',NULL)",
                        f"INSERT OR REPLACE INTO entries VALUES(2,0,'{{}}','{h}','x','k')",
                        f"INSERT INTO entries VALUES(3,0,'{{}}','{h}','x',NULL)",
                        f"INSERT INTO entries VALUES(2,0,'{{}}','{a.hash}','x',NULL)"):
                with self.subTest(sql=sql), self.assertRaises(sqlite3.IntegrityError): l.db.execute(sql)
        self.assertEqual(l.verify()["count"], 2)
    def test_foreign_files_are_left_alone(self):
        db = sqlite3.connect(self.path); db.execute("CREATE TABLE invoices(x)"); db.close()
        before = pathlib.Path(self.path).read_bytes()
        with self.assertRaises(NotALedger): DurableLedger(self.path)
        self.assertEqual(pathlib.Path(self.path).read_bytes(), before)
        with open(self.path, "wb") as f: f.write(b"not a database, just text " * 50)
        with self.assertRaises(NotALedger): DurableLedger(self.path)

class Verify(Base):
    def restore(self, data):
        with open(self.path, "wb") as f: f.write(data)
    def fill(self, n=6):
        l = self.open()
        for i in range(n): l.append({"n": i, "amount": 100})
        a = l.anchor(); l.close(); return a
    def test_every_single_column_edit_is_detected(self):
        self.fill(); orig = pathlib.Path(self.path).read_bytes()
        for seq in range(6):
            for col, val in (("payload", '{"amount":1,"n":0}'), ("payload", "["), ("timestamp", 7),
                             ("prev_hash", "f" * 64), ("hash", "f" * 64), ("seq", 77),
                             ("payload", '{"amount":999,"amount":100,"n":%d}' % seq),   # duplicate key
                             ("payload", '{"amount": 100, "n": %d}' % seq)):            # same value, other text
                with self.subTest(seq=seq, col=col, val=val):
                    self.restore(orig); self.tamper(f"UPDATE entries SET {col}=? WHERE seq=?", val, seq)
                    l = DurableLedger(self.path)
                    try: self.assertRaises(LedgerCorrupt, l.verify)
                    finally: l.close()
    def test_deleting_the_middle_is_detected(self):
        self.fill(); self.tamper("DELETE FROM entries WHERE seq=2")
        with self.assertRaises(LedgerCorrupt): self.open().verify()
    def test_chain_must_start_at_zero(self):
        self.fill(1); h = M.entry_hash(5, 1, {}, M.GENESIS_PREV)
        self.tamper("UPDATE entries SET seq=5, timestamp=1, payload='{}', hash=?", h)
        with self.assertRaises(LedgerCorrupt): self.open().verify()
    def test_truncated_tail_needs_an_anchor(self):
        a = self.fill(); self.tamper("DELETE FROM entries WHERE seq=5"); l = self.open()
        self.assertEqual(l.verify()["count"], 5)            # undetectable without one: documented
        with self.assertRaises(LedgerCorrupt): l.verify(a)
    def test_rewrite_needs_an_anchor(self):
        a = self.fill(1); os.unlink(self.path); l = self.open(); l.append({"n": "forged"}); l.append({"n": 1})
        l.verify()
        with self.assertRaises(LedgerCorrupt): l.verify(a)
    def test_growth_keeps_the_anchor_valid(self):
        a = self.fill(); l = self.open(); l.append({"n": "new"}); self.assertEqual(l.verify(a)["count"], 7)

class Concurrency(Base):
    def test_threads_with_their_own_connection(self):
        errors = []
        def work(w):
            try:
                with DurableLedger(self.path, synchronous="OFF") as l:      # also races on creation
                    for i in range(25): l.append({"w": w, "i": i}, f"{w}-{i}")
            except Exception as e: errors.append(e)
        ts = [threading.Thread(target=work, args=(w,)) for w in range(8)]
        [t.start() for t in ts]; [t.join() for t in ts]
        l = self.open(); self.assertEqual(errors, []); self.assertEqual(l.verify()["count"], 200)
        for w in range(8): self.assertEqual([e.payload["i"] for e in l if e.payload["w"] == w], list(range(25)))

class Model(Base):
    def test_random_operations_match_a_list(self):
        rng = random.Random(7); l = self.open(synchronous="OFF"); model, keys, anchors = [], {}, []
        for step in range(400):
            op = rng.random(); p = {"r": rng.randrange(5)}; k = rng.choice([None, f"k{rng.randrange(60)}"])
            if op < .7:
                if k in keys and keys[k] != p:
                    with self.assertRaises(KeyConflict): l.append(p, k)
                else:
                    l.append(p, k)
                    if k not in keys: model.append(p)
                    if k: keys[k] = p
            elif op < .8: l.close(); l = self.open(synchronous="OFF")
            elif op < .9: anchors.append(l.anchor())
            else: self.assertEqual([e.payload for e in l], model)
        for a in anchors: l.verify(a)
        self.assertEqual([e.payload for e in l], model)

@unittest.skipUnless(os.environ.get("CHRONICLE_DIR"), "CHRONICLE_DIR not set")
class ChronicleCrossCheck(Base):
    def test_export_verifies_in_the_other_implementation(self):
        sys.path.insert(0, os.environ["CHRONICLE_DIR"]); import chronicle
        l = self.open(); rng = random.Random(3)
        for i in range(200):
            l.append({"i": i, "s": "".join(chr(rng.choice([rng.randrange(32), rng.randrange(0x20, 0xD800), 0x1F600])) for _ in range(9)),
                      "v": rng.choice([None, True, -2**70, [1, {"b": 2, "a": 1}], {}])})
        out = self.path + ".jsonl"; l.export_jsonl(out); c = chronicle.Chronicle(out)
        self.assertEqual((c.verify()[0], len(c.entries), c.head()), (True, 200, l.anchor()["head"]))

if __name__ == "__main__": unittest.main()
