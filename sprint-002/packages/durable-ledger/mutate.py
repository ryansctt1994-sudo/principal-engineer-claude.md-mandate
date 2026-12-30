"""Do the tests notice broken code? Applies one fault at a time to a copy and runs the tests.
Usage: python3 mutate.py   (about 30 s; faults that only show in a crash are the simulator's job)"""
import concurrent.futures as cf, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); CODE, TEST = "durable_ledger.py", "test_durable_ledger.py"
M = [
 ('BEGIN IMMEDIATE', 'BEGIN'), ('if old[2] != text:', 'if False:'), ('canonical(payload) == text ', 'True '),
 ('and seq == n ', ''), ('prev_hash == prev', 'True'), ('entry_hash(seq, ts, payload, prev) == digest', 'True'),
 ('n == anchor["count"] and prev', 'False and prev'), ('            _check_anchor(anchor)  ', '            pass  '), ('or count < 0 ', ''), ('if synchronous not in SYNCHRONOUS:', 'if False:'),
 ('synchronous: str = "EXTRA"', 'synchronous: str = "FULL"'), ('if not all(k is None or isinstance(k, str) for _, k in encoded):', 'if False:'), ('anchor is not None and n < anchor["count"]', 'False'),
 ('if canonical(json.loads(text)) != text:', 'if False:'), ('WHEN NEW.seq IS NOT (SELECT coalesce(max(seq), -1) + 1 FROM entries)', 'WHEN 0'),
 ('OR EXISTS (SELECT 1 FROM entries WHERE idem_key = NEW.idem_key)', ''), ("OR NEW.prev_hash IS NOT coalesce", "OR 0 AND NEW.prev_hash IS NOT coalesce"),
 ('BEFORE UPDATE ON entries\n  BEGIN SELECT RAISE(ABORT', 'BEFORE UPDATE ON entries\n  BEGIN SELECT RAISE(IGNORE') ,
 ('if (app, ver) != (APPLICATION_ID, SCHEMA_VERSION):', 'if False:'), ('                prev = digest\n', '                pass\n'),
 ('if not self._identify():      ', 'if True:      '), ('if not exists:   ', 'if True:   '), ('if journal not in JOURNAL:', 'if False:'), ('            if not isinstance(k, str):', '            if False:'), ('            _require_string_keys(v)\n    elif', '            pass\n    elif'),
 ('    elif isinstance(value, (list, tuple)):\n        for v in value:\n            _require_string_keys(v)\n', ''), ('self.db.execute("ROLLBACK")', 'self.db.execute("COMMIT")'),
 (', allow_nan=False', ''), ('if type(ts) is not int:', 'if False:'),
 ('if "locked" not in str(e) or time.monotonic() >= deadline:', 'if True:'), ('if got.lower() != journal.lower():', 'if False:')]

def run(m):
    a, b = m
    with open(f"{HERE}/{CODE}") as f: s = f.read()
    assert not a or s.count(a) == 1, (s.count(a), a)
    with tempfile.TemporaryDirectory() as d:
        shutil.copy(f"{HERE}/{TEST}", d); shutil.copytree(f"{HERE}/interop", f"{d}/interop")
        with open(f"{d}/{os.path.basename(CODE)}", "w") as f: f.write(s.replace(a, b) if a else s)
        try: r = subprocess.run([sys.executable, "-B", TEST], cwd=d, capture_output=True, timeout=60).returncode
        except subprocess.TimeoutExpired: r = "timeout"
    return m, r
if run(("", ""))[1] != 0: sys.exit("control failed: the unmodified code does not pass its own tests here")
with cf.ThreadPoolExecutor(4) as ex: res = list(ex.map(run, M))
alive = [m for m, r in res if r == 0]
print(f"control passes; {len(M) - len(alive)} of {len(M)} faults detected")
for m in alive: print("  survived:", m)
sys.exit(bool(alive))
