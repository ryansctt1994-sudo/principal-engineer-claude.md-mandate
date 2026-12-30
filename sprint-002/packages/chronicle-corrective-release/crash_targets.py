"""Crash targets for crashsim.py (package power-loss-simulator).
  CHRONICLE_ORIGINAL   directory holding upstream's chronicle.py (optional)
The corrected module in this package is always included."""
import os, sys
from crashsim import Spec
HERE = os.path.dirname(os.path.abspath(__file__))
def payload(i): return {"n": i, "pad": "abcdefghij" * (300 if i % 4 == 2 else 4)}
def use(d):
    if sys.path[0] != d: sys.path.insert(0, d); sys.modules.pop("chronicle", None)
    import chronicle; assert os.path.dirname(os.path.abspath(chronicle.__file__)) == d; return chronicle
class Target:
    def __init__(self, d, code): self.c = use(code).Chronicle(d + "/ledger"); self.t = 0
    def step(self, p): self.t += 1; self.c.append(p, self.t)
    def read(self):
        ok, why = self.c.verify()
        if not ok: raise ValueError(why)
        return [e.payload for e in self.c.entries]
    def close(self): pass
S = [payload(i) for i in range(8)]
TARGETS = {"Chronicle corrected": Spec(lambda d: Target(d, HERE + "/chronicle"), S, {"n": "after"}, model=list, expect="unknown")}
if o := os.environ.get("CHRONICLE_ORIGINAL"): TARGETS["Chronicle original"] = Spec(lambda d: Target(d, os.path.abspath(o)), S, {"n": "after"}, model=list, expect="unsafe")
