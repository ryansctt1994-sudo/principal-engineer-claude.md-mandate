"""Competing writers, random SIGKILL, restart, retry. Real processes on a real disk.
Usage: python3 killtest.py sqlite|CHRONICLE_DIR [SECONDS]
Checks atomicity and concurrency, not power loss: the page cache survives a kill."""
import collections, os, random, signal, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
def worker(kind, path, ackpath, wid, start):
    ack = os.open(ackpath, os.O_WRONLY | os.O_CREAT | os.O_APPEND)
    if kind == "sqlite":
        from durable_ledger import DurableLedger; l = DurableLedger(path)
        put = lambda i: l.append({"w": wid, "i": i, "pad": "x" * 9000}, f"{wid}-{i}").hash
    else:
        sys.path.insert(0, kind); from chronicle import Chronicle; l = Chronicle(path)
        put = lambda i: l.append({"w": wid, "i": i, "pad": "x" * 9000}).hash
    while True: os.write(ack, f"{start} {put(start)}\n".encode()); start += 1
def main(kind, seconds):
    rng, kills, W = random.Random(5), 0, 4
    with tempfile.TemporaryDirectory(dir=HERE) as d:
        path = d + "/ledger"; acks = [f"{d}/ack{w}" for w in range(W)]
        def nxt(w): return len(open(acks[w]).readlines()) if os.path.exists(acks[w]) else 0
        spawn = lambda w: subprocess.Popen([sys.executable, __file__, "--worker", kind, path, acks[w], str(w), str(nxt(w))], stderr=subprocess.PIPE)
        ps = [spawn(w) for w in range(W)]; end = time.time() + seconds; errors = []
        while time.time() < end:
            time.sleep(rng.uniform(.08, .25)); w = rng.randrange(W); ps[w].send_signal(signal.SIGKILL); ps[w].wait()
            err = ps[w].stderr.read().decode().strip()
            if err: errors.append(err.splitlines()[-1])
            kills += 1; ps[w] = spawn(w)
        for p in ps: p.kill(); p.wait()
        if kind == "sqlite":
            from durable_ledger import DurableLedger; l = DurableLedger(path); l.verify(); rows = [(e.payload, e.hash) for e in l]; l.close()
        else:
            sys.path.insert(0, kind); from chronicle import Chronicle; l = Chronicle(path); ok, m = l.verify(); assert ok, m; rows = [(e.payload, e.hash) for e in l.entries]
        have = {h for _, h in rows}; acked = [x.split()[1] for a in acks if os.path.exists(a) for x in open(a)]
        lost = sum(h not in have for h in acked); dup = sum(c - 1 for c in collections.Counter((p["w"], p["i"]) for p, _ in rows).values())
        print(f"{kind.rsplit('/',1)[-1]}: {kills} kills, {len(rows)} entries, {len(acked)} acknowledged, {lost} lost, {dup} duplicates from retries, {len(errors)} worker errors {errors[:2]}")
        return lost or errors or (dup and kind == "sqlite")
if __name__ == "__main__":
    if sys.argv[1] == "--worker": worker(*sys.argv[2:5], int(sys.argv[5]), int(sys.argv[6]))
    else: sys.exit(1 if main(sys.argv[1] if sys.argv[1] == "sqlite" else os.path.abspath(sys.argv[1]), float((sys.argv + ["20"])[2])) else 0)
