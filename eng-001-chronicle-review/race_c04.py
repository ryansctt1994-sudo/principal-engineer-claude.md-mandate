"""C-04 with real processes and no forced schedule: can merely opening a ledger destroy an acknowledged append?
Usage: python3 race_c04.py DIR SECONDS"""
import multiprocessing as mp, os, sys, tempfile, time
sys.path.insert(0, os.path.abspath(sys.argv[1]))
import chronicle as C
def reader(p, stop):
    while not stop.is_set():
        try: C.Chronicle(p)
        except Exception: pass
def main():
    end = time.time() + float(sys.argv[2]); rounds = lost = 0; big = "x" * 4_000_000
    while time.time() < end:
        with tempfile.TemporaryDirectory() as d:
            p = d + "/l.jsonl"; w = C.Chronicle(p); w.append({"n": 0}); stop = mp.Event()
            rs = [mp.Process(target=reader, args=(p, stop)) for _ in range(3)]
            [r.start() for r in rs]; time.sleep(.03)
            for i in range(3): w.append({"b": big})
            stop.set(); [r.join() for r in rs]
            left = open(p, "rb").read().count(b"\n"); rounds += 1; lost += left < 4
    print(f"{lost} of {rounds} rounds lost acknowledged entries"); return lost
if __name__ == "__main__": sys.exit(1 if main() else 0)
