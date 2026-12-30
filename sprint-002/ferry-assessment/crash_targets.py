"""FERRY v0.5 and the two storage candidates as targets for the power-loss simulator.
Set FERRY_DIR to the FERRY release. Steps: three records, a forget, two more records.
Source files live outside the traced directory: they are the user's, not the ledger's."""
import os, sys, tempfile, shutil
from pathlib import Path
from crashsim import Spec
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.environ["FERRY_DIR"], HERE + "/candidates"]
import provenance_ledger as pl
from safe_files import SafeFileLedger
from sqlite_store import SqliteLedger
pad = "- a benign line that stays\n"
STEPS = [("record", "a", pad * 60), ("record", "b", pad * 3 + "- poison\n"), ("record", "b", pad * 4 + "- poison\n"), ("forget", "b", "poison"), ("record", "a", pad * 61), ("record", "c", "- last\n")]

class Target:
    def __init__(self, d, cls): self.l = cls(Path(d)); self.src = Path(tempfile.mkdtemp())
    def step(self, s):
        op, name, arg = s; p = self.src / name
        if op == "record": p.write_text(arg); self.l.record(p, origin="Kai", when="T")
        else:
            if not p.exists(): p.write_text(pad * 4 + "- poison\n")             # after the restart midway
            self.l.forget_line(p, arg, origin="Kai", when="T")
    def read(self):
        bad = self.l.verify()
        if bad: raise ValueError(bad[0])
        return [(e["kind"], Path(e["path"]).name, self.l._object_text(e["content_sha256"])) for e in self.l.entries()]
    def close(self):
        getattr(self.l, "close", lambda: None)(); shutil.rmtree(self.src, ignore_errors=True)

def model(steps):
    """What read() must return. A forget also removes the earlier objects that held the text."""
    out = []
    for op, name, arg in steps:
        if op == "record": out.append((op, name, arg))
        else:
            last = next(t for _, n, t in reversed(out) if n == name)
            out = [(k, n, None if t and arg in t else t) for k, n, t in out]
            out.append((op, name, "".join(x for x in last.splitlines(True) if arg not in x)))
    return out
def spec(cls, expect): return Spec(lambda d: Target(d, cls), STEPS, ("record", "d", "- extra\n"), model, expect)
TARGETS = {"FERRY v0.5 original": spec(pl.Ledger, "unsafe"), "FERRY candidate: safe files": spec(SafeFileLedger, "unknown"), "FERRY candidate: SQLite": spec(SqliteLedger, "safe")}
