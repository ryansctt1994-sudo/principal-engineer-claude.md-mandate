"""Evaluate every method on stored scores. Usage: evaluate.py dev|heldout|external [--frozen]
--frozen uses version 0.1.0, the code as it was when the held-out set was first run.
Needs no model; `external` reads SciFact's text from SCIFACT_DIR. With FERRY_DIR set, the FERRY auditor's verdicts are recomputed; otherwise the
stored ones are used. Thresholds of the simple baselines are chosen on dev only."""
import json, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + ("/frozen_0.1.0" if "--frozen" in sys.argv else "/..")); sys.dont_write_bytecode = True
from claimalign import LABELS, Claim, align
SUFFIX = "_frozen" if "--frozen" in sys.argv else ""
def load(name): return json.load(open(f"{HERE}/scores_{name}.json"))

def auditor(rows, name):
    """FERRY auditor v0.1: disagreement / agreement / unique, as it would report the pair."""
    cache = f"{HERE}/auditor_{name}.json"
    if os.environ.get("FERRY_DIR"):
        sys.path.insert(0, os.environ["FERRY_DIR"]); import ferry_auditor as fa
        def claim(src, t):
            got = fa.extract_claims(src, t)
            if len(got) == 1: return got[0]
            return fa.Claim(src, t.strip(" ."), 1, fa.classify_authority(t), bool(fa.NEGATION.search(t)), fa.NUMBERS.findall(t), sorted(set(fa.IDENT.findall(t))), bool(fa.RECEIPT.search(t)))   # below its length limit
        out = []
        for r in rows: a, b = claim("A", r["a"]), claim("B", r["b"]); out.append("insufficient" if fa.similarity(a, b) <= .30 else "contradictory" if fa.disagreement_reasons([a, b]) else "equivalent")
        json.dump(out, open(cache, "w"))
    return json.load(open(cache))
def jaccard(r): a, b = Claim.parse(r["a"]).terms, Claim.parse(r["b"]).terms; return len(a & b) / len(a | b) if a | b else 0
def banded(score):
    """insufficient / compatible / equivalent by two thresholds, the best pair on dev."""
    dev = load("dev"); xs = [(score(r), r["label"]) for r in dev]; grid = [i / 20 for i in range(1, 20)]; f = lambda s, lo, hi: "insufficient" if s < lo else "compatible" if s < hi else "equivalent"
    lo, hi = max(((l, h) for l in grid for h in grid if l <= h), key=lambda t: sum(f(s, *t) == y for s, y in xs)); return lambda rows: [f(score(r), lo, hi) for r in rows]
def nli_only(r):
    if max(r["ab"]["contradiction"], r["ba"]["contradiction"]) >= .5: return "contradictory"
    e = min(r["ab"]["entailment"], r["ba"]["entailment"]), max(r["ab"]["entailment"], r["ba"]["entailment"]); return "equivalent" if e[0] >= .5 else "compatible" if e[1] >= .5 else "insufficient"
def ours(r, nli=False, sim=False):
    n = (lambda p, h: r["ab"] if p == r["a"] else r["ba"]) if nli else None; return align(r["a"], r["b"], n, (lambda a, b: r["cos"]) if sim else None).label
METHODS = {"always 'compatible'": lambda R, n: ["compatible"] * len(R), "FERRY auditor v0.1": auditor, "word overlap": lambda R, n: banded(jaccard)(R), "embeddings (MiniLM)": lambda R, n: banded(lambda r: r["cos"])(R), "NLI (RoBERTa-large)": lambda R, n: [nli_only(r) for r in R],
           "claimalign, rules only": lambda R, n: [ours(r) for r in R], "claimalign + embeddings": lambda R, n: [ours(r, sim=True) for r in R], "claimalign + NLI + embeddings": lambda R, n: [ours(r, True, True) for r in R]}

def f1(y, p, c): tp = sum(a == b == c for a, b in zip(y, p)); n = p.count(c) + y.count(c); return 2 * tp / n if n else 0.0
def measure(y, p):
    ans = [(a, b) for a, b in zip(y, p) if b]; tp = sum(a == b == "contradictory" for a, b in ans); said = p.count("contradictory"); other = [b for a, b in zip(y, p) if a != "contradictory"]
    return {"accuracy": sum(a == b for a, b in ans) / len(y), "answered": len(ans) / len(y), "accuracy when answered": sum(a == b for a, b in ans) / len(ans), "macro F1": sum(f1(y, p, c) for c in LABELS) / 7,
            "contradiction precision": tp / said if said else None, "contradiction recall": tp / y.count("contradictory"), "false disagreement": other.count("contradictory") / len(other)}
def interval(ok, n=4000): rng = random.Random(1); m = sorted(sum(rng.choices(ok, k=len(ok))) / len(ok) for _ in range(n)); return m[int(.025 * n)], m[int(.975 * n)]
def seven(name):
    rows = load(name); y = [r["label"] for r in rows]; res = {}; pct = lambda v: "   -" if v is None else f"{100 * v:4.0f}"
    print(f"{name}: {len(rows)} pairs, 12 per label. Percent.\n{'':31}{'accuracy (95% CI)':>18}{'answered':>10}{'acc. ans.':>10}{'macro F1':>10}{'contra P':>10}{'contra R':>10}{'false dis.':>11}")
    for m, fn in METHODS.items():
        p = fn(rows, name); x = measure(y, p); lo, hi = interval([a == b for a, b in zip(y, p)]); res[m] = {**x, "ci": [lo, hi], "predictions": p}
        print(f"{m:31}{pct(x['accuracy'])} ({100 * lo:3.0f} to {100 * hi:3.0f}){pct(x['answered']):>10}{pct(x['accuracy when answered']):>10}{pct(x['macro F1']):>10}{pct(x['contradiction precision']):>10}{pct(x['contradiction recall']):>10}{pct(x['false disagreement']):>11}")
    best = res["claimalign + NLI + embeddings"]["predictions"]; print("\nclaimalign + NLI + embeddings, rows = truth:\n" + " " * 16 + "".join(f"{c[:9]:>11}" for c in LABELS) + f"{'abstained':>11}")
    for c in LABELS: print(f"{c:16}" + "".join(f"{sum(a == c and b == d for a, b in zip(y, best)) or '.':>11}" for d in (*LABELS, None)))
    json.dump(res, open(f"{HERE}/results_{name}{SUFFIX}.json", "w"), indent=1)
def external():
    res = {}; rows = load("cathedral"); print(f"Cathedral: {len(rows)} real claim pairs matched by the FERRY auditor; read by hand, none is a contradiction.\nPairs reported as contradictory:")
    for m, fn in METHODS.items():
        if m[0] != "a": p = fn(rows, "cathedral"); res["cathedral " + m] = p; print(f"  {m:31}{p.count('contradictory'):3}   abstained {p.count(None)}")
    if not os.environ.get("SCIFACT_DIR"): print("\nSCIFACT_DIR not set: SciFact skipped (its text is not redistributed here)"); return
    from score_models import scifact
    rows = load("scifact"); text = scifact(os.environ["SCIFACT_DIR"]); assert [t[3] for t in text] == [r["id"] for r in rows]
    for r, t in zip(rows, text): r["a"], r["b"] = t[0], t[1]
    y = ["contradictory" if r["label"] == "CONTRADICT" else r["label"] for r in rows]
    print(f"\nSciFact dev (expert labels): {len(rows)} evidence/claim pairs, " + ", ".join(f"{y.count(c)} {c}" for c in ("SUPPORT", "contradictory", "NEI")) + f". Percent.\n{'':33}{'contra P':>10}{'contra R':>10}{'F1':>6}{'false dis. on SUPPORT':>23}{'on NEI':>8}{'abstained':>11}")
    for m, fn in METHODS.items():
        if m[0] == "a": continue
        p = fn(rows, "scifact"); tp = sum(a == b == "contradictory" for a, b in zip(y, p)); P = tp / max(1, p.count("contradictory")); R = tp / y.count("contradictory"); fd = lambda c: sum(a == c and b == "contradictory" for a, b in zip(y, p)) / y.count(c)
        res["scifact " + m] = {"precision": P, "recall": R, "false on SUPPORT": fd("SUPPORT"), "false on NEI": fd("NEI"), "abstained": p.count(None)}; print(f"  {m:31}{100 * P:10.0f}{100 * R:10.0f}{200 * P * R / max(P + R, 1e-9):6.0f}{100 * fd('SUPPORT'):23.0f}{100 * fd('NEI'):8.0f}{p.count(None):11}")
    json.dump(res, open(f"{HERE}/results_external{SUFFIX}.json", "w"), indent=1)
if __name__ == "__main__": external() if sys.argv[1] == "external" else seven(sys.argv[1])
