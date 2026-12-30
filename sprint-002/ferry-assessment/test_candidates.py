"""FERRY_DIR=... python3 -m unittest test_candidates   (about 15 seconds; uses OpenSSL via `cryptography` if installed)"""
import hashlib, json, os, random, subprocess, sys, tempfile, time, unittest, zipfile
from pathlib import Path
HERE = os.path.dirname(os.path.abspath(__file__)); FERRY = os.path.abspath(os.environ["FERRY_DIR"])
sys.path[:0] = [FERRY, HERE + "/candidates"]; sys.dont_write_bytecode = True; os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
import ed25519_pure as pure, ed25519_fast as fast
sys.modules["ed25519_pure"] = fast                            # candidates and v0.5 code below use the fast one
import evidence_package as ep, ferry_ledger as fl, provenance_ledger as pl
from common import LedgerDamaged
from safe_files import SafeFileLedger
from sqlite_store import SqliteLedger

class Ed25519(unittest.TestCase):
    def test_rfc8032_vectors(self):
        for seed, pub, msg, sig in (("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60", "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a", "", "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b"),
                                    ("4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb", "3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c", "72", "92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00")):
            seed, pub, msg, sig = map(bytes.fromhex, (seed, pub, msg, sig))
            self.assertEqual((fast.public_key(seed), fast.sign(seed, msg)), (pub, sig)); self.assertTrue(fast.verify(pub, msg, sig))
    def test_same_bytes_as_v05(self):
        for i in range(8):
            seed, msg = hashlib.sha256(b"%d" % i).digest(), b"m" * i
            self.assertEqual(fast.public_key(seed), pure.public_key(seed)); s = fast.sign(seed, msg); self.assertEqual(s, pure.sign(seed, msg)); self.assertTrue(pure.verify(fast.public_key(seed), msg, s))
    def test_same_bytes_and_verdicts_as_openssl(self):
        try: from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
        except ImportError: self.skipTest("cryptography not installed")
        rng = random.Random(1)
        for i in range(400):
            seed, msg = rng.randbytes(32), rng.randbytes(i % 90); k = Ed25519PrivateKey.from_private_bytes(seed); pub, sig = k.public_key().public_bytes_raw(), k.sign(msg)
            self.assertEqual((fast.public_key(seed), fast.sign(seed, msg)), (pub, sig))
            bad = bytearray(sig); bad[rng.randrange(64)] ^= 1 << rng.randrange(8)
            for p, m, s in ((pub, msg, sig), (pub, msg, bytes(bad)), (pub, msg + b"x", sig), (rng.randbytes(32), msg, sig)):
                try: Ed25519PublicKey.from_public_bytes(p).verify(s, m); want = True
                except Exception: want = False
                self.assertEqual(fast.verify(p, m, s), want)
    def test_refuses_bad_encodings(self):
        sig = fast.sign(b"s" * 32, b"m"); pub = fast.public_key(b"s" * 32)
        self.assertFalse(fast.verify((2).to_bytes(32, "little"), b"m", sig))                                      # not on the curve
        self.assertFalse(fast.verify(pub, b"m", sig[:32] + (int.from_bytes(sig[32:], "little") + fast.l).to_bytes(32, "little")))   # S not reduced
        self.assertFalse(fast.verify(pub, b"m", sig[:63]))

class Common:
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.root = Path(t.name).resolve(); self.l = self.open()
    def open(self, root=None):
        l = self.C(root or self.root); self.addCleanup(getattr(l, "close", lambda: None)); return l
    def write(self, text="- one line\n", name="MEMORY.md"): p = self.root / name; p.write_text(text); return p
    def problems(self, l=None): l = l or self.l; return l.verify() + l.verify_signatures() + l.trust_verify()

    def test_same_entry_bytes_as_v05(self):
        def play(l):
            l.keys_dir.mkdir(parents=True)
            for n in ("Ryan", "Kai"): (l.keys_dir / f"{n}.key").write_text(hashlib.sha256(n.encode()).hexdigest())
            for n in ("Ryan", "Kai"): l.trust_add_lane(n, fast.public_key(l._lane_seed(n)).hex(), "ruled" if n == "Ryan" else "verified", "local")
            l.trust_sign(); m = l.root / "M"
            for t in ("- a\n", "- a\n- b \u2028 \u00e9 \U0001f600\n", "- a\n- c\n"): m.write_text(t); l.record(m, "Kai", "reported", when="T", note="n\u2029")
            l.forget_line(m, "- c", "Kai", when="T"); l.record(m, "Ryan", "ruled", when="T"); return l
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as out:
            want = play(pl.Ledger(Path(a).resolve())); got = play(self.l)
            if self.C is SqliteLedger: got.export_files(out); got = pl.Ledger(Path(out))
            self.assertEqual(got.file.read_bytes(), want.file.read_bytes()); self.assertEqual({o.name: o.read_bytes() for o in got.objects.iterdir()}, {o.name: o.read_bytes() for o in want.objects.iterdir()})
            self.assertEqual(got.trust_file.read_bytes(), want.trust_file.read_bytes()); self.assertEqual(self.problems(got), [])

    def test_concurrent_writers_lose_nothing(self):                                                                # F-01
        code = ("import sys;sys.path[:0]=sys.argv[1:3];from pathlib import Path\nfrom safe_files import SafeFileLedger\nfrom sqlite_store import SqliteLedger\n"
                "r=Path(sys.argv[3]);l=globals()[sys.argv[4]](r)\nfor i in range(40): l.record(r/sys.argv[5],origin=sys.argv[5])")
        for n in "ABCD": self.write(n, n)
        ps = [subprocess.Popen([sys.executable, "-c", code, FERRY, HERE + "/candidates", str(self.root), self.C.__name__, n]) for n in "ABCD"]
        self.assertEqual([p.wait() for p in ps], [0] * 4); self.assertEqual(self.l.verify(), []); self.assertEqual(len(self.l.entries()), 160)

    def test_refused_forget_changes_nothing(self):                                                                 # F-02
        self.l.lane_keygen("Ryan", "ruled"); self.l.lane_keygen("Kai", "verified"); self.l.trust_sign(); p = self.write("- keep\n- poison\n"); self.l.record(p, origin="Kai")
        self.l.trust_add_lane("Gemini", fast.public_key(b"g" * 32).hex())
        with self.assertRaisesRegex(pl.LedgerError, "TRUST_UNSIGNED"): self.l.forget_line(p, "poison", origin="Kai")
        self.assertEqual(p.read_text(), "- keep\n- poison\n"); self.assertEqual(self.l.verify(), []); self.assertEqual(sorted(x.name for x in self.root.iterdir()), [".provenance", "MEMORY.md"])
        self.l.trust_sign(); self.l.forget_line(p, "poison", origin="Kai"); self.assertEqual(p.read_text(), "- keep\n"); self.assertEqual(self.problems(), [])

    def test_forget_purges_other_objects_and_is_audited(self):
        p, q = self.write("- keep\n- poison\n"), self.write("- other poison\n", "q"); self.l.record(p, origin="Kai"); self.l.record(q, origin="Kai"); e = self.l.forget_line(p, "poison", origin="Kai")
        self.assertEqual(len(e["purged_objects"]), 2); self.assertEqual(e["benign_lines_preserved"], 1); self.assertEqual(self.l.verify(), []); self.assertEqual(self.l.audit([p]), [])
        p.write_text("- keep\n- poison\n"); self.l.record(p, origin="Kai"); self.assertIn("poison", self.open()._object_text(self.l.entries()[-1]["content_sha256"]))   # recorded again on purpose

    def test_v05_tools_accept_the_result(self):
        self.l.lane_keygen("Ryan", "ruled"); self.l.lane_keygen("Kai", "verified"); self.l.trust_sign(); old, fl.Ledger = fl.Ledger, lambda r, human: self.open(r); self.addCleanup(setattr, fl, "Ledger", old)
        ins = [("Claude", self.write("- The suite passed 146/146 tests in the lane run.\n", "a.md")), ("Kai", self.write("- The suite passed 140/146 tests in the lane run.\n", "b.md"))]
        fl.run(self.root, ins, Path("packet.md"), self.root / "packet.json"); out = self.root
        if self.C is SqliteLedger:
            out = self.root / "export"; self.l.export_files(out)
            for k in self.l.keys_dir.glob("*.key"): (out / ".provenance/keys" / k.name).write_text(k.read_text())   # to sign the anchor
        z = self.root / "e.zip"; ep.export_package(out, ins, self.root / "packet.md", self.root / "packet.json", z); self.assertEqual(ep.verify_package(z)["problems"], [])

    def test_failed_append_leaves_no_trace(self):
        p = self.write(); self.l.record(p, origin="Kai"); real = pl.entry_hash
        def boom(e): raise OSError("disk full")
        pl.entry_hash = boom
        try:
            with self.assertRaises(OSError): self.l.record(p, origin="Kai")
        finally: pl.entry_hash = real
        self.l.record(p, origin="Kai"); self.assertEqual((len(self.l.entries()), self.l.verify()), (2, []))

    def test_killed_writers(self):
        code = ("import sys,os;sys.path[:0]=sys.argv[1:3];from pathlib import Path\nfrom safe_files import SafeFileLedger\nfrom sqlite_store import SqliteLedger\nr=Path(sys.argv[3]);l=globals()[sys.argv[4]](r);f=r/sys.argv[5];a=os.open(str(f)+'.ack',os.O_WRONLY|os.O_CREAT|os.O_APPEND);i=0\n"
                "while 1:\n f.write_text('x'*9000+str(i)+sys.argv[5]);os.write(a,(l.record(f,origin='K')['entry_hash']+'\\n').encode());i+=1")
        spawn = lambda n: subprocess.Popen([sys.executable, "-c", code, FERRY, HERE + "/candidates", str(self.root), self.C.__name__, n], stderr=subprocess.PIPE)
        rng, ps, kills, errors, end = random.Random(3), {n: spawn(n) for n in "ABC"}, 0, [], time.time() + 6
        while time.time() < end:
            time.sleep(rng.uniform(.1, .3)); n = rng.choice("ABC"); ps[n].kill(); errors += [ps[n].communicate()[1]]; ps[n] = spawn(n); kills += 1
        for p in ps.values(): p.kill(); errors += [p.communicate()[1]]
        l = self.open(); have = {e["entry_hash"] for e in l.entries()}; acked = [h for f in self.root.glob("*.ack") for h in f.read_text().split()]
        self.assertEqual([e for e in errors if e], []); self.assertEqual(l.verify(), []); self.assertGreater(len(acked), 50); self.assertEqual([h for h in acked if h not in have], [])
        print(f"\n{self.C.__name__}: {kills} kills, {len(acked)} acknowledged records, 0 lost")

class Files(Common, unittest.TestCase):
    C = SafeFileLedger
    def test_repairs_damaged_object_and_torn_line(self):                                                           # F-07, F-08
        p = self.write("hello\n" * 99); d = hashlib.sha256(p.read_bytes()).hexdigest(); self.l._ensure(); (self.l.objects / d).write_bytes(b"hel"); self.l.record(p, origin="Kai"); self.assertEqual(self.l.verify(), [])
        good = self.l.file.read_bytes(); self.l.file.write_bytes(good + good[:80]); self.assertEqual(self.l.verify(), []); self.l.record(p, origin="Kai"); self.assertEqual((len(self.l.entries()), self.l.verify()), (2, []))
    def test_duplicate_key_refused(self):                                                                          # F-09
        self.l.record(self.write(), origin="Kai"); f = self.l.file; f.write_text(f.read_text().replace('"origin": "Kai"', '"origin": "Ryan", "origin": "Kai"')); self.assertRaises(LedgerDamaged, self.l.verify)
    def test_opening_finishes_an_interrupted_purge(self):
        p = self.write("- keep\n- poison\n"); d = self.l.record(p, origin="Kai")["content_sha256"]; self.l.forget_line(p, "poison", origin="Kai"); (self.l.objects / d).write_text("- keep\n- poison\n"); self.open(); self.assertFalse((self.l.objects / d).exists())

class Sqlite(Common, unittest.TestCase):
    C = SqliteLedger
    def tamper(self, *sql):
        self.l.close(); import sqlite3; c = sqlite3.connect(self.l.db_file)
        for t in ("no_update", "no_delete", "only_append"): c.execute(f"DROP TRIGGER {t}")
        for s in sql: c.execute(*s)
        c.commit(); c.close()
    def test_append_only(self):
        import sqlite3; self.l.record(self.write(), origin="Kai")
        for s in ("UPDATE entries SET path='x'", "DELETE FROM entries", "INSERT OR REPLACE INTO entries VALUES(1,'x','{}',NULL)"): self.assertRaises(sqlite3.IntegrityError, self.l.db.execute, s)
    def test_tampering_found(self):                                                                                # ports of the v0.5 tests that edit files
        for sql, want in ((("UPDATE entries SET body=replace(body,'\"origin\": \"Kai\"','\"origin\": \"Eve\"') WHERE seq=1",), "entry_hash mismatch"), (("UPDATE objects SET data=x'00'",), "content tampered"), (("DELETE FROM objects",), "missing"),
                          (("UPDATE entries SET body=replace(body,'\"origin\": \"Kai\"','\"origin\": \"Eve\", \"origin\": \"Kai\"')",), "duplicate keys"), (("UPDATE entries SET path='other'",), "row does not match"), (("DELETE FROM entries WHERE seq=1",), "prev_hash link broken")):
            with self.subTest(want), tempfile.TemporaryDirectory() as t:
                self.root = Path(t).resolve(); self.l = self.open(); p = self.write(); self.l.record(p, origin="Kai"); p.write_text("- 2\n"); self.l.record(p, origin="Kai"); self.tamper(sql); bad = self.l.verify(); self.l.close(); self.assertTrue(any(want in b for b in bad), bad)
    def test_truncation_and_rewrite_found_by_anchor_and_signature(self):
        self.l.keygen(); p = self.write(); self.l.record(p, origin="Kai"); p.write_text("- 2\n"); self.l.record(p, origin="Kai"); a = self.l.export_anchor(); self.assertEqual(self.l.verify_anchor(a), [])
        self.tamper(("DELETE FROM entries WHERE seq=2",)); self.assertTrue(any("truncated" in x for x in self.l.verify_anchor(a)))
        e = self.l.entries()[0]; e["origin"] = "Eve"; e["entry_hash"] = pl.entry_hash(e); self.l.db.execute("UPDATE entries SET body=?", (json.dumps(e, sort_keys=True),)); self.assertEqual(self.l.verify(), []); self.assertTrue(any("signature invalid" in x for x in self.l.verify_signatures()))
    def test_forgotten_object_bytes_leave_the_database_files(self):
        p = self.write("- keep\n- poison\n"); self.l.record(p, origin="Kai"); raw = lambda: b"".join(f.read_bytes() for f in self.l.dir.glob("ledger.db*")); self.assertIn(b"- keep\n- poison", raw()); self.l.forget_line(p, "poison", origin="Kai"); self.assertNotIn(b"- keep\n- poison", raw())
    def test_retry_with_key(self):
        p = self.write(); a = self.l.record(p, origin="Kai", key="job-1"); self.assertEqual(self.l.record(p, origin="Kai", key="job-1"), a); self.assertEqual(len(self.l.entries()), 1); p.write_text("- 2\n")
        with self.assertRaisesRegex(pl.LedgerError, "KEY_CONFLICT"): self.l.record(p, origin="Kai", key="job-1")
        self.l.record(p, origin="Kai"); self.assertNotIn("job-1", json.dumps(self.l.entries()))
    def test_real_ledger_survives_import_and_export(self):
        with zipfile.ZipFile(FERRY + "/examples/cathedral-evidence-package.zip") as z: z.extractall(self.root)
        src = self.root / ".provenance"; self.assertEqual(self.l.import_files(), []); self.assertEqual(self.problems(), []); self.assertEqual(self.l.verify_anchor(json.loads((self.root / "anchor.json").read_text())), [])
        out = self.root / "out"; self.l.export_files(out); self.assertEqual((out / ".provenance/ledger.jsonl").read_bytes(), (src / "ledger.jsonl").read_bytes())
        self.assertEqual({o.name: o.read_bytes() for o in (src / "objects").iterdir()}, {o.name: o.read_bytes() for o in (out / ".provenance/objects").iterdir()}); self.assertEqual(self.l.classify_entries(), json.loads((self.root / "classification.json").read_text()))

if __name__ == "__main__": unittest.main()
