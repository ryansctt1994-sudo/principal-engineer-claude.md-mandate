"""Crash targets for the three OMNIS stores that write to disk. Run with crashsim.py.
  OMNIS_FOUNDATION  OMNIS foundation/ directory, as published
  OMNIS_PATCHED     the same directory with the patch applied"""
import json, os, sqlite3, sys, tempfile
from crashsim import Spec

def use(d, module):
    """Import a module from d, dropping any OMNIS module that was loaded from another copy."""
    d = os.path.abspath(d)
    if sys.path[0] != d:
        sys.path.insert(0, d)
        for n, m in list(sys.modules.items()):
            f = getattr(m, "__file__", None)
            if f and os.path.basename(os.path.dirname(f)) == "foundation": del sys.modules[n]
    m = __import__(module); assert os.path.dirname(os.path.abspath(m.__file__)) == d, m.__file__
    return m

def text(i): return "x" * (3000 if i % 4 == 2 else 40)
class Ledger:
    """ledger_v2.LedgerV2, which opens its database through omnis.Ledger."""
    def __init__(self, d, code): self.l = use(code, "ledger_v2").LedgerV2(d + "/ledger")
    def step(self, ns): self.l.put_batch([{"id": f"T{n}", "title": text(n), "status": "s", "provenance": {"branch": "b"}, "body": n} for n in ns])
    def read(self): return [json.loads(r[0])["body"] for r in self.l.db.execute("SELECT body FROM records ORDER BY rowid")]
    def close(self): self.l.close()
class Stage:
    """evidence.Stage: staged assessments."""
    def __init__(self, d, code): self.s = use(code, "evidence").Stage(d + "/stage")
    def step(self, ns): self.s.ingest([dict(id=f"A{n}", namespace="n", subject="X1", snapshot="S1", revision=None, auditor="a", report=text(n), rubric="r", reported_grade="V1", claim_scope=None, locators=None, limitations=None, evidence=None) for n in ns], [])
    def read(self): self.s.export(); return [int(r[0][1:]) for r in self.s.db.execute("SELECT id FROM staged ORDER BY rowid")]
    def close(self): self.s.close()
SOURCE = None
def staged(digest):
    """A finished, read-only stage database outside the traced directory."""
    global SOURCE
    if SOURCE is None:
        t = {"subject": "X1"}; SOURCE = tempfile.mkdtemp(prefix="omnis-stage-") + "/stage"
        db = sqlite3.connect(SOURCE); db.execute("CREATE TABLE staged(kind,namespace,id,digest,body)")
        db.execute("INSERT INTO staged VALUES(?,?,?,?,?)", ("correction", "n", "C1", digest(t), json.dumps(t))); db.commit(); db.close()
    return SOURCE
class Journal:
    """reaudit.Journal: hash-chained review proposals, one transaction each."""
    def __init__(self, d, code):
        r = use(code, "reaudit"); self.digest = r.digest({"subject": "X1"}); self.j = r.Journal(staged(r.digest), d + "/journal")
    def step(self, ns):
        for n in ns: self.j.propose(dict(id=f"P{n}", namespace="n", correction_id="C1", staged_digest=self.digest, subject="X1", historical_revision=None, candidate_snapshot="S1", source="s", locator="l", observation=text(n), recommendation="reconsider", actor="a", source_access="x"))
    def read(self): self.j.verify(); return [int(r[0][1:]) for r in self.j.db.execute("SELECT id FROM proposals ORDER BY seq")]
    def close(self): self.j.close()

ONE, MANY = [[i] for i in range(8)], [[0], [1], [2], [3, 4, 5], [6], [7]]
TARGETS = {}
for env, name, expect in (("OMNIS_FOUNDATION", "as published", "unsafe"), ("OMNIS_PATCHED", "patched", "safe")):
    if c := os.environ.get(env):
        TARGETS[f"omnis/ledger_v2 {name}"] = Spec(lambda d, c=c: Ledger(d, c), MANY, [99], expect=expect)
        TARGETS[f"evidence.Stage {name}"] = Spec(lambda d, c=c: Stage(d, c), MANY, [99], expect=expect)
        TARGETS[f"reaudit.Journal {name}"] = Spec(lambda d, c=c: Journal(d, c), ONE, [99], expect=expect)
