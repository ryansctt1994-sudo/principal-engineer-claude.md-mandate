"""Matched workloads for FERRY storage. Usage: FERRY_DIR=... python3 bench.py   (about 60 seconds)
Every configuration starts from the same exported ledger and records the same files in the same
order. Rounds are interleaved, so drift in the machine hits all of them alike."""
import json, os, shutil, statistics as st, subprocess, sys, tempfile, time
from pathlib import Path
HERE = os.path.dirname(os.path.abspath(__file__)); F = os.path.abspath(os.environ["FERRY_DIR"]); sys.path[:0] = [F, HERE + "/candidates"]; sys.dont_write_bytecode = True
import ed25519_pure as pure, ed25519_fast as fast, provenance_ledger as pl
from safe_files import SafeFileLedger
from sqlite_store import SqliteLedger
STORES = {"original": pl.Ledger, "safe files": SafeFileLedger, "SQLite": SqliteLedger}
text = lambda i: "".join(f"- line {j} of note, revision {i if j == i % 40 else 0}\n" for j in range(40))

def fixture(root, n, signed):
    """A ledger of n entries over 20 files, as v0.5 files and as a database."""
    pl.ed25519_pure = fast; l = SqliteLedger(root)
    if signed: l.lane_keygen("Ryan", "ruled"); l.lane_keygen("Kai", "verified"); l.trust_sign()
    with l._transaction():
        for i in range(n): p = root / f"f{i % 20}"; p.write_text(text(i)); l.record(p, origin="Kai", when="T")
    l.db.execute("PRAGMA wal_checkpoint(TRUNCATE)"); l.close(); (root / ".provenance/db").mkdir(); (root / ".provenance/ledger.db").rename(root / ".provenance/db/ledger.db")
    l = SqliteLedger(root); l.db_file = root / ".provenance/db/ledger.db"; l.export_files(root); l.close()

def variant(src, name):
    d = Path(tempfile.mkdtemp(dir=src.parent)); shutil.rmtree(d); shutil.copytree(src, d); p = d / ".provenance"
    if name == "SQLite": shutil.rmtree(p / "objects", ignore_errors=True); (p / "ledger.jsonl").unlink(missing_ok=True); (p / "db/ledger.db").rename(p / "ledger.db")
    shutil.rmtree(p / "db", ignore_errors=True); return d
def size(d): return sum(f.stat().st_size for f in d.rglob("*") if f.is_file())
def disk(d): return sum(f.stat().st_blocks * 512 for f in d.rglob("*") if f.is_file())
def ms(fn): a = time.perf_counter(); r = fn(); return (time.perf_counter() - a) * 1e3, r

def main():
    out = {"python": sys.version.split()[0], "sqlite": __import__("sqlite3").sqlite_version, "record_ms": [], "read_ms": [], "throughput": [], "bytes": []}
    with tempfile.TemporaryDirectory(dir=HERE) as t:
        t = Path(t)
        print(f"{'record() in ms':58}{'median':>9}{'p99':>9}")
        for n, signed, rounds in ((100, True, 12), (100, False, 150), (1000, False, 60), (10000, False, 25)):
            src = t / f"src{n}{signed}"; src.mkdir(); fixture(src, n, signed)
            cfg = [(s, a) for a in ((pure, fast) if signed else (fast,)) for s in STORES]; ls = {}; times = {c: [] for c in cfg}
            for s, a in cfg: ls[s, a] = STORES[s](variant(src, s))
            for i in range(rounds):
                for c in cfg:
                    pl.ed25519_pure = c[1]; p = ls[c].root / f"f{i % 20}"; p.write_text(text(n + i)); times[c].append(ms(lambda: ls[c].record(p, origin="Kai", when="T"))[0])
            for (s, a), v in times.items():
                v.sort(); label = f"{n:6} entries, {'signed, ' + ('v0.5 Ed25519' if a is pure else 'fast Ed25519') if signed else 'unsigned'}, {s}"; r = {"entries": n, "signed": signed, "ed25519": ("v0.5" if a is pure else "fast") if signed else None, "store": s, "median": st.median(v), "p99": v[int(len(v) * .99)], "rounds": rounds}
                out["record_ms"].append(r); print(f"{label:58}{r['median']:9.2f}{r['p99']:9.2f}", flush=True)
            if not signed:
                for s in STORES:
                    l = ls[s, fast]; med = lambda fn, k=7: st.median(ms(fn)[0] for _ in range(k))
                    row = {"entries": n, "store": s, "last receipt of one file": med(lambda: l._last_for("f3")), "all entries": med(l.entries), "verify": med(l.verify, 3)}
                    out["read_ms"].append(row); p = l.root / ".provenance"
                    if s == "SQLite": l.db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
                    out["bytes"].append({"entries": n, "store": s, "bytes": size(p), "disk": disk(p)})
        print(f"\n{'reading, ms (median)':34}{'last receipt':>14}{'all entries':>13}{'verify':>10}{'MB':>8}{'MB on disk':>12}")
        for r, b in zip(out["read_ms"], out["bytes"]): print(f"{r['entries']:6} entries, {r['store']:16}{r['last receipt of one file']:14.3f}{r['all entries']:13.2f}{r['verify']:10.2f}{b['bytes'] / 1e6:8.1f}{b['disk'] / 1e6:12.1f}")
        code = ("import os,sys,time;sys.path[:0]=sys.argv[1:3];from pathlib import Path;import provenance_ledger as pl,ed25519_fast;pl.ed25519_pure=ed25519_fast\nfrom safe_files import SafeFileLedger\nfrom sqlite_store import SqliteLedger\n"
                "r=Path(sys.argv[3]);l=globals()[sys.argv[4]](r);f=r/('w'+sys.argv[5]);k=0;l.entries();time.sleep(max(0,float(sys.argv[6])-time.time()));e=time.time()+4\nwhile time.time()<e: f.write_text(str(k)*50+sys.argv[5]);l.record(f,origin='K',when='T');k+=1\nprint(k)")
        print("\nrecords per second over 4 s, unsigned, starting from 100 entries (v0.5 left out: concurrent writers corrupt it)")
        for s in ("safe files", "SQLite"):
            for w in (1, 4):
                d = variant(t / "src100False", s); at = str(time.time() + 1)
                ps = [subprocess.Popen([sys.executable, "-c", code, F, HERE + "/candidates", str(d), STORES[s].__name__, str(i), at], stdout=subprocess.PIPE) for i in range(w)]
                total = sum(int(p.communicate()[0]) for p in ps); l = STORES[s](d); assert l.verify() == [] and len(l.entries()) == 100 + total
                out["throughput"].append({"store": s, "writers": w, "per_second": total / 4}); print(f"  {s:12} {w} writer(s): {total / 4:7.0f}", flush=True)
    json.dump(out, open(HERE + "/results_bench.json", "w"), indent=1)
main()
