"""Append latency and open+verify time. Usage: python3 bench.py [CORRECTED_CHRONICLE_DIR]   (5 s)
The original Chronicle is the copy in interop/; without an argument the corrected one is left out.
Rounds are interleaved so that drift in the disk hits every configuration alike."""
import importlib.util, os, statistics as st, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from durable_ledger import DurableLedger
def load(d, name):
    s = importlib.util.spec_from_file_location(name, d + "/chronicle.py"); m = importlib.util.module_from_spec(s); sys.modules[name] = m; s.loader.exec_module(m); return m.Chronicle
HERE = os.path.dirname(os.path.abspath(__file__)); O = load(HERE + "/interop/chronicle", "orig"); F = load(sys.argv[1], "fixed") if sys.argv[1:] else None; P = {"event": "x" * 200, "n": 1}
with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(__file__))) as d:
    fd = os.open(d + "/raw", os.O_CREAT | os.O_WRONLY)
    def raw(): os.write(fd, b"x" * 400); os.fsync(fd)
    o, f = O(d + "/o"), F(d + "/f") if F else None
    w, e, n = (DurableLedger(f"{d}/{j}{s}", journal=j, synchronous=s) for j, s in (("WAL", "EXTRA"), ("DELETE", "EXTRA"), ("WAL", "NORMAL")))
    B = [(P, None)] * 100
    cfg = {"bare write + fsync": (raw, 1), "Chronicle original": (lambda: o.append(P), 1), "Chronicle corrected": (lambda: f.append(P), 1),
           "SQLite WAL (default)": (lambda: w.append(P), 1), "SQLite DELETE EXTRA": (lambda: e.append(P), 1),
           "SQLite WAL NORMAL (not durable)": (lambda: n.append(P), 1), "SQLite WAL (default), batches of 100": (lambda: w.append_batch(B), 100)}
    if not F: del cfg["Chronicle corrected"]
    t = {k: [] for k in cfg}
    for _ in range(600):
        for k, (fn, c) in cfg.items():
            a = time.perf_counter(); fn(); t[k].append((time.perf_counter() - a) / c * 1e6)
    print(f"{'microseconds per entry':38}{'median':>9}{'p99':>9}")
    for k, v in t.items(): print(f"{k:38}{st.median(v):9.0f}{sorted(v)[int(len(v) * .99)]:9.0f}")
    N = 50_000; big = DurableLedger(d + "/big"); big.append_batch([(P, None)] * N); big.export_jsonl(d + "/big.jsonl"); big.close()
    def timed(fn): a = time.perf_counter(); r = fn(); return r, time.perf_counter() - a
    print(f"\n{N} entries: seconds to")
    for k, mk in [("Chronicle original", lambda: O(d + "/big.jsonl"))] + ([("Chronicle corrected", lambda: F(d + "/big.jsonl"))] if F else []) + [("SQLite", lambda: DurableLedger(d + "/big"))]:
        c, a = timed(mk); r, b = timed(c.verify); print(f"  {k:24} open {a:6.3f}   verify {b:6.3f}")
