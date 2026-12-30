"""Power-loss simulation for ledger implementations (Linux, gcc).

1. Run a fixed workload under iotrace.so, which logs every write, truncate, fsync,
   create, unlink and directory fsync, plus a marker at each acknowledged append.
2. For a crash after every logged operation, build disk states the fault model allows:
   whatever was fsynced survives; anything later may survive in part.
3. Open each state with the implementation under test and check:
     opens      no exception, and verify() passes
     durable    every acknowledged entry is present
     atomic     the entries are a prefix of what was submitted, never part of a batch
     writable   one more append works and survives a reopen

Fault models for data not yet fsynced:
   ordered   per file, a prefix of the operations, the last possibly cut at a sector
   reorder   any subset of 512-byte sectors (what POSIX permits; harsher than ext4 defaults)
Names (create/unlink) become durable only through a directory fsync, in order.
Not modelled: drives that lie about flushes, bit rot, garbage in unwritten sectors, a
second crash during recovery, mmap writes.

Usage: python3 crashsim.py [--chronicle LABEL=DIR ...] [--omnis FOUNDATION_DIR] [--seeds N]
"""
import argparse, collections, hashlib, json, multiprocessing as mp, os, random, shutil
import struct, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); SECTOR = 512
sys.path.insert(0, os.path.dirname(HERE))

# --- workload: list of batches; Chronicle takes batches of one ------------------------
def payload(i): return {"n": i, "pad": "abcdefghij" * (300 if i % 4 == 2 else 4)}
def batches(kind):
    sizes = [1, 1, 1, 1, 1, 1, 1, 1] if kind == "chronicle" else [1, 1, 1, 3, 1, 1]
    out, n = [], 0
    for s in sizes:
        out.append([payload(i) for i in range(n, n + s)]); n += s
    return out

class SqliteImpl:
    def __init__(self, path, journal, sync):
        import durable_ledger
        self.l = durable_ledger.DurableLedger(path, journal=journal, synchronous=sync)
    def append(self, b, ts): self.l.append_batch([(p, None) for p in b], ts)
    def payloads(self): self.l.verify(); return [e.payload for e in self.l]
    def close(self): self.l.close()
class ChronicleImpl:
    def __init__(self, path, d):
        if sys.path[0] != d: sys.path.insert(0, d); sys.modules.pop("chronicle", None)
        import chronicle
        self.c = chronicle.Chronicle(path)
    def append(self, b, ts):
        for p in b: self.c.append(p, ts)
    def payloads(self):
        ok, msg = self.c.verify()
        if not ok: raise ValueError(msg)
        return [e.payload for e in self.c.entries]
    def close(self): pass
class OmnisImpl:
    """OMNIS foundation/ledger_v2.py, optionally with PRAGMA synchronous changed after opening."""
    def __init__(self, path, d, sync):
        if sys.path[0] != d: sys.path.insert(0, d)
        import ledger_v2
        self.l = ledger_v2.LedgerV2(path)
        if sync: self.l.db.execute(f"PRAGMA synchronous={sync}")
    def append(self, b, ts):
        self.l.put_batch([{"id": f"T{9999 if p['n'] == 'after' else p['n']}", "title": "t", "status": "s",
                           "provenance": {"branch": "b"}, "body": p} for p in b])
    def payloads(self): return [json.loads(r[0])["body"] for r in self.l.db.execute("SELECT body FROM records ORDER BY rowid")]
    def close(self): self.l.close()
IMPL = {"sqlite": SqliteImpl, "chronicle": ChronicleImpl, "omnis": OmnisImpl}
def make(cfg, path): return IMPL[cfg[0]](path, *cfg[1:])

def workload(cfg, d):
    path, ack = d + "/ledger", os.open(d + "/ACK", os.O_WRONLY | os.O_CREAT | os.O_APPEND)
    impl, bs = make(cfg, path), batches(cfg[0])
    for i, b in enumerate(bs):
        if i == len(bs) // 2: impl.close(); impl = make(cfg, path)     # includes a checkpoint
        impl.append(b, i + 1); os.write(ack, b"a")
    impl.close()

# --- trace -> crash states ------------------------------------------------------------
def parse(log, d):
    out, i, b = [], 0, open(log, "rb").read()
    while i < len(b):
        pl, off, n = struct.unpack_from("<IQQ", b, i + 1); j = i + 21
        out.append((chr(b[i]), b[j:j + pl].decode()[len(d) + 1:], off, b[j + pl:j + pl + n])); i = j + pl + n
    return [e for e in out if not e[1].endswith("-shm")]

def apply(buf, op, off, data):
    if op == "T": del buf[off:]; buf.extend(bytes(off - len(buf)))
    else:
        if len(buf) < off: buf.extend(bytes(off - len(buf)))
        buf[off:off + len(data)] = data

def sectors(op, off, data):
    if op == "T": return [(op, off, data)]
    out = []
    while data:
        n = SECTOR - off % SECTOR; out.append((op, off, data[:n])); off += n; data = data[n:]
    return out

def data_choices(pending, model, rng, seeds):
    """Yield lists of data operations that reached the disk."""
    yield []
    if not pending: return
    yield pending
    pieces = [sectors(*p) for p in pending]; flat = [s for p in pieces for s in p]
    if model == "ordered":
        cuts = range(1, len(flat)) if len(flat) <= seeds else sorted(rng.sample(range(1, len(flat)), seeds))
        for c in cuts: yield flat[:c]
    else:
        for k in range(len(flat)) if len(flat) <= seeds else rng.sample(range(len(flat)), seeds):
            yield flat[:k] + flat[k + 1:]                              # lose exactly one sector
        for _ in range(seeds): yield [s for s in flat if rng.random() < .5]

def states(events, model, seeds):
    """Yield (acknowledged batches, {name: bytes}, event index)."""
    rng = random.Random(1); names, durable_names, pending_names = {}, {}, []
    synced, pending, acks, nfid = {}, collections.defaultdict(list), 0, 0
    def crash(i):
        for k in range(len(pending_names) + 1):
            ns = dict(durable_names)
            for op, name, fid in pending_names[:k]:
                if op == "C": ns[name] = fid
                else: ns.pop(name, None)
            busy = [f for f in ns.values() if pending[f]]
            options = {f: list(data_choices(pending[f], model, rng, seeds)) for f in busy}
            for r in range(max([len(o) for o in options.values()] or [1])):
                files = {}
                for name, f in ns.items():
                    buf = bytearray(synced[f])
                    if f in options:
                        o = options[f]; pick = o[r] if len(busy) == 1 and r < len(o) else rng.choice(o)
                        for w in pick: apply(buf, *w)
                    files[name] = bytes(buf)
                yield acks, files, i
    yield from crash(-1)
    for i, (op, name, off, data) in enumerate(events):
        if op == "A": acks += 1
        elif op == "C": nfid += 1; names[name] = nfid; synced[nfid] = b""; pending_names.append((op, name, nfid))
        elif op == "U": pending_names.append((op, name, names.pop(name)))
        elif op == "D":
            for o, n, f in pending_names:
                if o == "C": durable_names[n] = f
                else: durable_names.pop(n, None)
            pending_names.clear()
        elif op == "S":
            f = names[name]; buf = bytearray(synced[f])
            for w in pending[f]: apply(buf, *w)
            synced[f] = bytes(buf); pending[f] = []
        elif op in "WT": pending[names[name]].append((op, off, data))
        else: raise SystemExit(f"operation {op} on {name} is not modelled")
        yield from crash(i)

# --- checking -------------------------------------------------------------------------
def check(job):
    cfg, acks, files, i = job
    want = batches(cfg[0]); flat = [p for b in want for p in b]
    ends = [0]
    for b in want: ends.append(ends[-1] + len(b))
    d = tempfile.mkdtemp(dir="/dev/shm" if os.path.isdir("/dev/shm") else None)
    try:
        for n, c in files.items():
            with open(f"{d}/{n}", "wb") as f: f.write(c)
        try:
            impl = make(cfg, d + "/ledger"); got = impl.payloads()
        except Exception as e:
            return "opens", i, f"{type(e).__name__}: {e}"[:110]
        try:
            if got != flat[:len(got)] or len(got) not in ends: return "atomic", i, f"{len(got)} entries"
            if len(got) < ends[acks]: return "durable", i, f"{ends[acks]} acknowledged, {len(got)} present"
            try:
                impl.append([{"n": "after"}], 99); impl.close(); impl = make(cfg, d + "/ledger")
                assert impl.payloads() == got + [{"n": "after"}]
            except Exception as e: return "writable", i, f"{type(e).__name__}: {e}"[:110]
            return None
        finally: impl.close()
    finally: shutil.rmtree(d)

def run(label, cfg, model, seeds, pool, so):
    d = os.path.realpath(tempfile.mkdtemp()); log = d + ".log"
    try:
        subprocess.run([sys.executable, __file__, "--workload", json.dumps(cfg), d], check=True,
                       env={**os.environ, "IOTRACE_DIR": d, "IOTRACE_LOG": log, "LD_PRELOAD": so})
        events = parse(log, d)
    finally:
        shutil.rmtree(d); os.path.exists(log) and os.unlink(log)
    seen, jobs = set(), []
    for acks, files, i in states(events, model, seeds):
        h = hashlib.sha256(repr((acks, sorted(files.items()))).encode()).digest()
        if h not in seen: seen.add(h); jobs.append((cfg, acks, files, i))
    assert sum(e[0] == "A" for e in events) == len(batches(cfg[0]))
    bad = [r for r in pool.imap_unordered(check, jobs, 16) if r]
    kinds = collections.Counter(b[0] for b in bad)
    print(f"{label:34} {model:8} {len(events):5} {len(jobs):7} {len(bad):7}  "
          + ", ".join(f"{k}={v}" for k, v in sorted(kinds.items())), flush=True)
    for k in sorted(kinds): print(f"{'':10}first '{k}' failure: {min((b for b in bad if b[0] == k), key=lambda b: b[1])[1:]}")
    return {"config": label, "model": model, "operations": len(events), "states": len(jobs), "failures": dict(kinds)}

if __name__ == "__main__":
    if sys.argv[1:2] == ["--workload"]: workload(json.loads(sys.argv[2]), sys.argv[3]); sys.exit()
    ap = argparse.ArgumentParser(); ap.add_argument("--chronicle", action="append", default=[])
    ap.add_argument("--omnis"); ap.add_argument("--only", default=""); ap.add_argument("--seeds", type=int, default=12); ap.add_argument("--json"); a = ap.parse_args()
    configs = [("SQLite WAL, FULL (default)", ["sqlite", "WAL", "FULL"]),
               ("SQLite DELETE, EXTRA", ["sqlite", "DELETE", "EXTRA"]),
               ("SQLite DELETE, FULL", ["sqlite", "DELETE", "FULL"]),
               ("control: SQLite WAL, NORMAL", ["sqlite", "WAL", "NORMAL"]),
               ("control: SQLite DELETE, OFF", ["sqlite", "DELETE", "OFF"])]
    configs += [("Chronicle " + l, ["chronicle", os.path.abspath(p)]) for l, p in (c.split("=", 1) for c in a.chronicle)]
    if a.omnis: configs += [("OMNIS LedgerV2 as is", ["omnis", os.path.abspath(a.omnis), ""]),
                            ("OMNIS LedgerV2, synchronous=EXTRA", ["omnis", os.path.abspath(a.omnis), "EXTRA"])]
    configs = [c for c in configs if a.only in c[0]]
    with tempfile.TemporaryDirectory() as t:
        so = t + "/iotrace.so"; subprocess.run(["gcc", "-O2", "-shared", "-fPIC", "-o", so, HERE + "/iotrace.c", "-ldl"], check=True)
        print(f"{'configuration':34} {'model':8} {'ops':>5} {'states':>7} {'failed':>7}  failed check")
        res = []
        with mp.Pool() as pool:
            for l, c in configs:
                for m in ("ordered", "reorder"): res.append(run(l, c, m, a.seeds, pool, so))
    if a.json: json.dump(res, open(a.json, "w"), indent=1)
