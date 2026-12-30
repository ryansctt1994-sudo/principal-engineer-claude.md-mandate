"""Do the tests notice broken code? Applies one fault at a time to a copy and runs the tests.
Usage: python3 mutate.py   (about 30 s; faults that only show in a crash are the simulator's job)"""
import concurrent.futures as cf, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)) + "/chronicle"; CODE, TEST = "chronicle.py", "test_chronicle.py"
M = [
 ('fcntl.flock(fd, fcntl.LOCK_EX)', 'pass'), ('os.ftruncate(fd, self._offset); os.fsync(fd)\n                except', 'pass\n                except'),
 ('self._catch_up(fd)\n            e =', 'pass\n            e ='), ('_require_string_keys(payload)\n', 'pass\n'),
 ('payload = json.loads(json.dumps(payload), object_pairs_hook=_unique_pairs)', 'pass'), ('json.dumps(payload), object_pairs_hook=_unique_pairs)', 'json.dumps(payload))'), ('if len(d) != len(pairs):', 'if False:'),
 ('except (TypeError, ValueError, RecursionError) as e:', 'except ValueError as e:'), ('if os.fstat(fd).st_size == 0: ', 'if False: '),
 ('self._offset += len(line)', 'pass'), ('self._offset += cut', 'pass'), ('prefix.entries = chron.entries[:n]', 'prefix.entries = chron.entries')]

def run(m):
    a, b = m
    with open(f"{HERE}/{CODE}") as f: s = f.read()
    assert not a or s.count(a) == 1, (s.count(a), a)
    with tempfile.TemporaryDirectory() as d:
        shutil.copy(f"{HERE}/{TEST}", d)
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
