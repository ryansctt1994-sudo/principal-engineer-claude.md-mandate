"""Crash targets for crashsim.py (package power-loss-simulator): this ledger under its default
settings and under settings that must fail, which shows that the simulator can see a loss."""
import os, sys
from crashsim import Spec
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from durable_ledger import DurableLedger

def payload(i): return {"n": i, "pad": "abcdefghij" * (300 if i % 4 == 2 else 4)}
STEPS = [[payload(i) for i in ns] for ns in ([0], [1], [2], [3, 4, 5], [6], [7])]
class Target:
    def __init__(self, d, **settings): self.l = DurableLedger(d + "/ledger", **settings); self.t = 0
    def step(self, b): self.t += 1; self.l.append_batch([(p, None) for p in b], self.t)
    def read(self): self.l.verify(); return [e.payload for e in self.l]
    def close(self): self.l.close()
def spec(expect, **settings): return Spec(lambda d: Target(d, **settings), STEPS, [{"n": "after"}], expect=expect)
TARGETS = {"ledger, defaults (WAL, EXTRA)": spec("safe"), "ledger, DELETE with default level": spec("safe", journal="DELETE"),
           "control: DELETE, FULL": spec("unsafe", journal="DELETE", synchronous="FULL"), "control: WAL, NORMAL": spec("unsafe", synchronous="NORMAL"), "control: DELETE, OFF": spec("unsafe", journal="DELETE", synchronous="OFF")}
