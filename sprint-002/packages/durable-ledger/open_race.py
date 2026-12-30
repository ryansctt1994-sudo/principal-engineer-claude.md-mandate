"""Six processes open the same new ledger at the same moment and append one entry each.
Usage: python3 open_race.py [ROUNDS] [DIR_WITH_durable_ledger]   (200 rounds take 8 s)"""
import collections, multiprocessing as mp, os, sys, tempfile
sys.dont_write_bytecode = True
rounds = int((sys.argv + ["200"])[1]); sys.path.insert(0, sys.argv[2] if sys.argv[2:] else os.path.dirname(os.path.abspath(__file__)))
import durable_ledger as D
N = 6

def worker(path, barrier, results, i):
    barrier.wait()
    try:
        with D.DurableLedger(path) as l: l.append({"i": i}, key=str(i))
        results.put("ok")
    except Exception as e: results.put(f"{type(e).__name__}: {e}")

def main():
    said = collections.Counter(); short = 0
    for _ in range(rounds):
        with tempfile.TemporaryDirectory(dir=os.environ.get("BENCH_DIR")) as t:
            b, q = mp.Barrier(N), mp.Queue(); ps = [mp.Process(target=worker, args=(t + "/l", b, q, i)) for i in range(N)]
            for p in ps: p.start()
            said.update(q.get() for _ in ps)
            for p in ps: p.join()
            with D.DurableLedger(t + "/l") as l: l.verify(); short += len(l) != N
    failed = sum(n for w, n in said.items() if w != "ok")
    print(f"ledger {D.__version__ if hasattr(D, '__version__') else '0.1'}: {failed} of {rounds * N} opens failed, {short} of {rounds} ledgers incomplete", {w: n for w, n in said.items() if w != "ok"} or "")
    return failed or short
if __name__ == "__main__": sys.exit(1 if main() else 0)
