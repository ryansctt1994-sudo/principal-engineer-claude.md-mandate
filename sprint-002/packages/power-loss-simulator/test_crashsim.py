"""python3 -m unittest -v   (about 3 seconds)"""
import contextlib, io, os, tempfile, unittest
from unittest import mock
import crashsim
HERE = os.path.dirname(os.path.abspath(__file__)); TOYS = HERE + "/targets/toys.py"

class EndToEnd(unittest.TestCase):
    def test_every_toy_gets_its_known_verdict(self):
        with tempfile.TemporaryDirectory() as t, crashsim.mp.Pool() as pool:
            so = crashsim.build_tracer(t)
            for label, spec in crashsim.load(TOYS).items():
                failed = sum(crashsim.run(TOYS, label, m, 12, pool, so)["failed"] for m in ("ordered", "reorder"))
                self.assertEqual(spec.expect == "unsafe", failed > 0, label)

    def test_writes_the_tracer_cannot_see_are_refused(self):
        target = """import os, mmap
from crashsim import Spec
class T:
    def __init__(self, d, how):
        self.how = how; self.p = d + "/f"
        if not os.path.exists(self.p):
            with open(self.p, "wb") as f: f.write(bytes(4096)); f.flush(); os.fsync(f.fileno())
    def step(self, x):
        fd = os.open(self.p, os.O_RDWR)
        if self.how == "mmap": m = mmap.mmap(fd, 4096); m[x[0]] = 1; m.flush(); m.close()
        elif self.how == "writev": os.lseek(fd, x[0], 0); os.writev(fd, [b"a", b"b"])
        os.close(fd)
    def read(self): return []
    def close(self): pass
TARGETS = {h: Spec(lambda d, h=h: T(d, h), [[1], [2]], [3]) for h in ("mmap", "writev")}"""
        with tempfile.TemporaryDirectory() as t:
            so = crashsim.build_tracer(t); p = t + "/unseen.py"
            with open(p, "w") as f: f.write(target)
            for how in ("mmap", "writev"):
                with self.subTest(how=how), self.assertRaisesRegex(SystemExit, "misses changes to f"): crashsim.trace(p, how, so)

class Model(unittest.TestCase):
    def files(self, events, model="ordered"): return [f for _, f, _ in crashsim.states(events, model, 8)]
    def test_unsynced_file_may_be_absent_empty_or_whole(self):
        got = self.files([("C", "a", 0, b""), ("W", "a", 0, b"hi")])
        for want in ({}, {"a": b""}, {"a": b"hi"}): self.assertIn(want, got)
    def test_synced_file_with_synced_name_is_certain(self):
        ev = [("C", "a", 0, b""), ("W", "a", 0, b"hi"), ("S", "a", 0, b""), ("D", "", 0, b"")]
        self.assertEqual([f for _, f, i in crashsim.states(ev, "reorder", 8) if i == 3], [{"a": b"hi"}])
    def test_directory_sync_covers_only_its_own_names(self):
        ev = [("M", "s", 0, b""), ("C", "s/a", 0, b""), ("D", "s", 0, b"")]
        self.assertIn({}, [f for _, f, i in crashsim.states(ev, "ordered", 8) if i == 2])       # s itself can vanish, and a with it
    def test_unlink_can_be_undone_until_directory_sync(self):
        base = [("C", "a", 0, b""), ("D", "", 0, b""), ("U", "a", 0, b"")]
        self.assertIn({"a": b""}, self.files(base)[-2:]); self.assertEqual([f for _, f, i in crashsim.states(base + [("D", "", 0, b"")], "ordered", 8) if i == 3], [{}])
    def test_rename_is_all_or_nothing(self):
        ev = [("C", "a", 0, b""), ("D", "", 0, b""), ("R", "a", 0, "b")]
        self.assertEqual([f for _, f, i in crashsim.states(ev, "ordered", 8) if i == 2], [{"a": b""}, {"b": b""}])
    def test_ordered_never_skips_and_reorder_can(self):
        ev = [("C", "a", 0, b""), ("D", "", 0, b""), ("W", "a", 0, b"x" * 512), ("W", "a", 512, b"y" * 512)]
        hole = {"a": bytes(512) + b"y" * 512}
        self.assertNotIn(hole, self.files(ev, "ordered")); self.assertIn(hole, self.files(ev, "reorder"))

class ClearErrors(unittest.TestCase):
    """A mistake in the user's own target must be named, not end in a simulator traceback or, worse, a verdict."""
    def main(self, code):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            with open(d + "/t.py", "w") as f: f.write(code)
            return crashsim.main([d + "/t.py"])
    TARGET = ("import os, sys\nif '--workload' in sys.argv: sys.stderr = None   # keep the expected traceback out of the test output\nfrom crashsim import Spec\nclass T:\n    def __init__(s, d): pass\n    def step(s, x): %s\n"
              "    def read(s): return []\n    def close(s): pass\nTARGETS = {'t': Spec(T, steps=[[1]], extra=[2])}\n")
    def test_a_target_that_fails_by_itself(self):
        for bad in ("raise RuntimeError('mine')", "os._exit(3)"):
            with self.subTest(bad), self.assertRaisesRegex(SystemExit, "'t' failed while its own steps ran"): self.main(self.TARGET % bad)
    def test_a_path_that_is_not_a_python_file(self):
        for bad in (HERE + "/targets/toys", HERE + "/iotrace.c"):
            with self.subTest(bad), self.assertRaisesRegex(SystemExit, "is not a Python file"): crashsim.load(bad)
    def test_a_file_without_targets(self):
        with self.assertRaisesRegex(SystemExit, "defines no TARGETS"): self.main("x = 1\n")
    def test_missing_compiler(self):
        with mock.patch("crashsim.shutil.which", return_value=None), self.assertRaisesRegex(SystemExit, "gcc is needed"): self.main(self.TARGET % "pass")

if __name__ == "__main__": unittest.main()
