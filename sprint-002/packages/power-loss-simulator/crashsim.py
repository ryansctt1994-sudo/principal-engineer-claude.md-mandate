#!/usr/bin/env python3
"""Power-loss simulation for software that stores data in files (Linux, gcc, Python 3.10+).

1. Run a target's steps under iotrace.so, which logs every write, truncate, fsync, create,
   rename, unlink, mkdir and directory fsync, plus a marker each time a step has returned.
2. For a crash after every logged operation, build the disk states the fault model allows:
   whatever was fsynced survives; anything later may survive in part.
3. Open each state with the target's own code and check:
     opens      no exception (read() should also run the target's own verification)
     durable    every step that had returned is present
     atomic     the contents equal the state after some whole number of steps
     writable   one more step works and survives a reopen

Fault models for file contents not yet fsynced:
   ordered   per file, a prefix of the operations, the last possibly cut at a sector
   reorder   any subset of 512-byte sectors (what POSIX permits; harsher than ext4 defaults)
Names (create, rename, unlink, mkdir) become durable only through an fsync of their own
directory; without one, a crash keeps a prefix of the outstanding name changes.
Not modelled: drives that lie about flushes, bit rot, garbage in unwritten sectors, a second
crash during recovery, mmap writes, several processes. A pass is not a proof.

A target file defines TARGETS = {label: Spec(...)}; see README.md and targets/.
Usage: python3 crashsim.py TARGET.py ... [--only TEXT] [--seeds N] [--model M] [--json FILE]
Exit status: 0 if every target met its expectation (Spec.expect), 1 if not."""
from __future__ import annotations
import argparse, collections, hashlib, importlib.util, itertools, json, multiprocessing as mp, os
import random, shutil, struct, subprocess, sys, tempfile
from dataclasses import dataclass
from typing import Any, Callable

HERE = os.path.dirname(os.path.abspath(__file__)); SECTOR = 512

@dataclass
class Spec:
    """open(directory) returns an object with step(x), read() and close(). read() must raise
    if the stored data does not verify, and otherwise return something comparable with ==."""
    open: Callable[[str], Any]
    steps: list
    extra: Any                                                # one more step, tried after recovery
    model: Callable[[list], Any] = lambda steps: list(itertools.chain.from_iterable(steps))
    expect: str = "safe"                                      # "safe", "unsafe" (a control) or "unknown"

def load(path: str) -> dict[str, Spec]:
    path = os.path.abspath(path); name = "crashsim_target_" + hashlib.sha256(path.encode()).hexdigest()[:12]
    if name not in sys.modules:
        sys.modules.setdefault("crashsim", sys.modules[__name__])
        spec = importlib.util.spec_from_file_location(name, path)
        if spec is None: raise SystemExit(f"crashsim: {path} is not a Python file")
        m = importlib.util.module_from_spec(spec)
        sys.modules[name] = m; spec.loader.exec_module(m)
    if not hasattr(sys.modules[name], "TARGETS"): raise SystemExit(f"crashsim: {path} defines no TARGETS")
    return sys.modules[name].TARGETS

def workload(spec: Spec, d: str):
    ack = os.open(d + "/ACK", os.O_WRONLY | os.O_CREAT | os.O_APPEND); t = spec.open(d)
    for i, s in enumerate(spec.steps):
        if i == len(spec.steps) // 2: t.close(); t = spec.open(d)       # a clean restart midway
        t.step(s); os.write(ack, b"a")
    t.close()

# --- trace -> crash states ------------------------------------------------------------
def parse(log: str, d: str):
    with open(log, "rb") as f: b = f.read()
    out, i, cut = [], 0, lambda p: p[len(d) + 1:]
    while i < len(b):
        pl, off, n = struct.unpack_from("<IQQ", b, i + 1); j = i + 21
        op, path, data = chr(b[i]), cut(b[j:j + pl].decode()), b[j + pl:j + pl + n]; i = j + pl + n
        if path.endswith("-shm"): continue                              # SQLite rebuilds it on open
        if op == "R":
            if not data.startswith(d.encode() + b"/"): raise SystemExit("rename out of the traced directory is not modelled")
            data = cut(data.decode())
        out.append((op, path, off, data))
    return out

def apply(buf: bytearray, op, off, data):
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
    flat = [s for p in pending for s in sectors(*p)]
    if model == "ordered":
        cuts = range(1, len(flat)) if len(flat) <= seeds else sorted(rng.sample(range(1, len(flat)), seeds))
        for c in cuts: yield flat[:c]
    else:
        for k in range(len(flat)) if len(flat) <= seeds else rng.sample(range(len(flat)), seeds):
            yield flat[:k] + flat[k + 1:]                               # lose exactly one sector
        for _ in range(seeds): yield [s for s in flat if rng.random() < .5]

def rename_into(ns: dict, change):
    op, a, b, node = change
    if op == "R": ns.pop(a, None); ns[b] = node
    elif op in "CM": ns[a] = node
    else: ns.pop(a, None)

def states(events, model, seeds):
    """Yield (returned steps, {name: bytes or None for a directory}, event index)."""
    rng = random.Random(1); live, durable, outstanding = {}, {}, []     # name -> node; node 0 is a directory
    synced, pending, acks, nodes = {}, collections.defaultdict(list), 0, 0
    parent = os.path.dirname
    def crash(i):
        for k in range(len(outstanding) + 1):
            ns = dict(durable)
            for c in outstanding[:k]: rename_into(ns, c)
            for name in sorted(ns):                                     # a name needs its directory
                if parent(name) and parent(name) not in ns: del ns[name]
            busy = [f for f in ns.values() if f and pending[f]]
            options = {f: list(data_choices(pending[f], model, rng, seeds)) for f in busy}
            for r in range(max([len(o) for o in options.values()] or [1])):
                files = {}
                for name, f in ns.items():
                    if not f: files[name] = None; continue
                    buf = bytearray(synced[f])
                    if f in options:
                        o = options[f]; pick = o[r] if len(busy) == 1 and r < len(o) else rng.choice(o)
                        for w in pick: apply(buf, *w)
                    files[name] = bytes(buf)
                yield acks, files, i
    yield from crash(-1)
    for i, (op, name, off, data) in enumerate(events):
        change = None
        if op == "A": acks += 1
        elif op == "C": nodes += 1; synced[nodes] = b""; change = (op, name, None, nodes)
        elif op == "M": change = (op, name, None, 0)
        elif op in "UX": change = (op, name, None, None)
        elif op == "R":
            if not live[name]: raise SystemExit("renaming a directory is not modelled")
            change = (op, name, data, live[name])
        elif op == "D":
            mine = [c for c in outstanding if parent(c[2] or c[1]) == name]
            for c in mine: rename_into(durable, c); outstanding.remove(c)
        elif op == "S":
            f = live[name]; buf = bytearray(synced[f])
            for w in pending[f]: apply(buf, *w)
            synced[f] = bytes(buf); pending[f] = []
        elif op in "WT": pending[live[name]].append((op, off, data))
        else: raise SystemExit(f"operation {op} on {name} is not modelled")
        if change: rename_into(live, change); outstanding.append(change)
        yield from crash(i)

# --- checking -------------------------------------------------------------------------
def check(job):
    path, label, acks, files, i = job; spec = load(path)[label]
    d = tempfile.mkdtemp(dir="/dev/shm" if os.path.isdir("/dev/shm") else None); t = None
    err = lambda e: f"{type(e).__name__}: {e}"[:140]
    try:
        for n in sorted(files):
            if files[n] is None: os.mkdir(f"{d}/{n}")
            else:
                with open(f"{d}/{n}", "wb") as f: f.write(files[n])
        try: t = spec.open(d); got = t.read()
        except Exception as e: return "opens", i, err(e)
        fits = [k for k in range(len(spec.steps) + 1) if spec.model(spec.steps[:k]) == got]
        if not fits: return "atomic", i, "contents match no whole number of steps"
        if max(fits) < acks: return "durable", i, f"{acks} steps had returned, {max(fits)} present"
        try:
            t.step(spec.extra); t.close(); t = spec.open(d)
            assert t.read() == spec.model(spec.steps[:max(fits)] + [spec.extra]), "contents differ after one more step"
        except Exception as e: return "writable", i, err(e)
        return None
    finally:
        if t is not None:
            try: t.close()
            except Exception: pass
        shutil.rmtree(d)

def build_tracer(directory: str) -> str:
    so = directory + "/iotrace.so"
    if not shutil.which("gcc"): raise SystemExit("crashsim: gcc is needed to build the tracer and was not found")
    subprocess.run(["gcc", "-O2", "-shared", "-fPIC", "-o", so, HERE + "/iotrace.c", "-ldl"], check=True); return so

def replay(events) -> dict:
    """{name: bytes, or None for a directory} after every traced operation."""
    ns, data, nodes = {}, {}, 0
    for op, name, off, arg in events:
        if op == "C": nodes += 1; ns[name] = nodes; data[nodes] = bytearray()
        elif op == "M": ns[name] = 0
        elif op in "UX": ns.pop(name, None)
        elif op == "R": ns[arg] = ns.pop(name)
        elif op in "WT": apply(data[ns[name]], op, off, arg)
    return {n: bytes(data[f]) if f else None for n, f in ns.items()}

def check_complete(events, d):
    """The traced operations must rebuild exactly the files that are really there. If they do not,
    the target writes in a way iotrace does not see, and a "safe" verdict would mean nothing."""
    real = {}
    for root, dirs, files in os.walk(d):
        for n in dirs: real[os.path.relpath(os.path.join(root, n), d)] = None
        for n in files:
            p = os.path.join(root, n); name = os.path.relpath(p, d)
            if name != "ACK" and not name.endswith("-shm"):
                with open(p, "rb") as f: real[name] = f.read()
    seen = replay(events); wrong = sorted(n for n in seen.keys() | real.keys() if seen.get(n, 0) != real.get(n, 0))
    if wrong: raise SystemExit(f"the trace misses changes to {', '.join(wrong[:5])}: the target uses a system call that iotrace.c does not log")

def trace(path, label, so):
    d = os.path.realpath(tempfile.mkdtemp()); log = d + ".log"
    try:
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "--workload", os.path.abspath(path), label, d],
                           env={**os.environ, "IOTRACE_DIR": d, "IOTRACE_LOG": log, "LD_PRELOAD": so})
        if r.returncode: raise SystemExit(f"crashsim: {label!r} failed while its own steps ran (status {r.returncode}, any error is above); nothing was simulated")
        events = parse(log, d); check_complete(events, d); return events
    finally:
        shutil.rmtree(d); os.path.exists(log) and os.unlink(log)

def run(path, label, model, seeds, pool, so):
    spec = load(path)[label]; events = trace(path, label, so); seen, jobs = set(), []
    assert sum(e[0] == "A" for e in events) == len(spec.steps)
    for acks, files, i in states(events, model, seeds):
        h = hashlib.sha256(repr((acks, sorted(files.items()))).encode()).digest()
        if h not in seen: seen.add(h); jobs.append((path, label, acks, files, i))
    bad = [r for r in pool.imap_unordered(check, jobs, 16) if r]; kinds = collections.Counter(b[0] for b in bad)
    print(f"{label:44} {model:8} {len(events):5} {len(jobs):7} {len(bad):7}  " + ", ".join(f"{k}={v}" for k, v in sorted(kinds.items())), flush=True)
    first = {k: min((b for b in bad if b[0] == k), key=lambda b: b[1:])[1:] for k in sorted(kinds)}
    for k, (i, why) in first.items(): print(f"{'':6}first '{k}' failure: after operation {i}: {why}")
    return {"target": label, "model": model, "operations": len(events), "states": len(jobs), "failed": len(bad), "failures": dict(sorted(kinds.items())), "first": first, "expect": spec.expect}

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("targets", nargs="+"); ap.add_argument("--only", default=""); ap.add_argument("--seeds", type=int, default=12)
    ap.add_argument("--model", choices=["ordered", "reorder"]); ap.add_argument("--json"); a = ap.parse_args(argv); res = []
    todo = [(p, l) for p in a.targets for l in load(p) if a.only in l]
    if not todo: ap.error("no target matches")
    with tempfile.TemporaryDirectory() as t, mp.Pool() as pool:
        so = build_tracer(t); print(f"{'target':44} {'model':8} {'ops':>5} {'states':>7} {'failed':>7}  failed check")
        for p, l in todo:
            for m in [a.model] if a.model else ["ordered", "reorder"]: res.append(run(p, l, m, a.seeds, pool, so))
    if a.json:
        with open(a.json, "w") as f: json.dump({"python": sys.version.split()[0], "platform": sys.platform, "seeds": a.seeds, "results": res}, f, indent=1)
    failed = {l: sum(r["failed"] for r in res if r["target"] == l) for _, l in todo}
    wrong = [r["target"] for r in res if (r["expect"] == "safe" and r["failed"]) or (r["expect"] == "unsafe" and not failed[r["target"]])]
    if wrong: print("not as expected: " + "; ".join(dict.fromkeys(wrong)))
    return 1 if wrong else 0

if __name__ == "__main__":
    if sys.argv[1:2] == ["--workload"]: workload(load(sys.argv[2])[sys.argv[3]], sys.argv[4])
    else: sys.exit(main())
