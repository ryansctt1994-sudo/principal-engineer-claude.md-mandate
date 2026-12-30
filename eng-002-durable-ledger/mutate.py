"""Do the tests notice broken code? Applies one fault at a time to a copy and runs the tests.
Usage: python3 mutate.py CHRONICLE_FIXED_DIR   (crash-only faults are the simulator's job)"""
import concurrent.futures as cf, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); CH = os.path.abspath(sys.argv[1])
L, C = "durable_ledger.py", "chronicle.py"
M = [(L, 'BEGIN IMMEDIATE', 'BEGIN'), (L, 'if old[2] != text:', 'if False:'), (L, 'canonical(payload) == text ', 'True '),
 (L, 'and seq == n ', ''), (L, 'prev_hash == prev', 'True'), (L, 'entry_hash(seq, ts, payload, prev) == digest', 'True'),
 (L, 'n == anchor["count"] and prev', 'False and prev'), (L, 'anchor and n < anchor["count"]', 'False'),
 (L, 'if canonical(json.loads(text)) != text:', 'if False:'), (L, 'WHEN NEW.seq IS NOT (SELECT coalesce(max(seq), -1) + 1 FROM entries)', 'WHEN 0'),
 (L, 'OR EXISTS (SELECT 1 FROM entries WHERE idem_key = NEW.idem_key)', ''), (L, "OR NEW.prev_hash IS NOT coalesce", "OR 0 AND NEW.prev_hash IS NOT coalesce"),
 (L, 'BEFORE UPDATE ON entries\n  BEGIN SELECT RAISE(ABORT', 'BEFORE UPDATE ON entries\n  BEGIN SELECT RAISE(IGNORE') ,
 (L, 'if (app, ver) != (APPLICATION_ID, SCHEMA_VERSION):', 'if False:'), (L, '                prev = digest\n', '                pass\n'),
 (L, 'if not self._identify():      ', 'if True:      '), (L, 'self.db.execute("ROLLBACK")', 'self.db.execute("COMMIT")'),
 (L, ', allow_nan=False', ''), (L, 'if type(ts) is not int:', 'if False:'),
 (C, 'fcntl.flock(fd, fcntl.LOCK_EX)', 'pass'), (C, 'os.ftruncate(fd, self._offset); os.fsync(fd)\n                except', 'pass\n                except'),
 (C, 'self._catch_up(fd)\n            e =', 'pass\n            e ='), (C, '_require_string_keys(payload)\n', 'pass\n'),
 (C, 'payload = json.loads(json.dumps(payload)) ', 'pass '), (C, 'if len(d) != len(pairs):', 'if False:'),
 (C, 'except (TypeError, ValueError, RecursionError) as e:', 'except ValueError as e:'), (C, 'if os.fstat(fd).st_size == 0: ', 'if False: '),
 (C, 'self._offset += len(line)', 'pass'), (C, 'self._offset += cut', 'pass'), (C, 'prefix.entries = chron.entries[:n]', 'prefix.entries = chron.entries')]
def run(m):
    f, a, b = m; src = HERE if f == L else CH
    s = open(f"{src}/{f}").read(); assert s.count(a) == 1, (s.count(a), a)
    with tempfile.TemporaryDirectory() as d:
        t = "test_" + f; shutil.copy(f"{src}/{t}", d); open(f"{d}/{f}", "w").write(s.replace(a, b))
        try: r = subprocess.run([sys.executable, t], cwd=d, capture_output=True, timeout=40).returncode
        except subprocess.TimeoutExpired: r = "timeout"
    return m, r
with cf.ThreadPoolExecutor(4) as ex: res = list(ex.map(run, M))
alive = [m for m, r in res if r == 0]
print(f"{len(M) - len(alive)} of {len(M)} faults detected")
for m in alive: print("  survived:", m)
