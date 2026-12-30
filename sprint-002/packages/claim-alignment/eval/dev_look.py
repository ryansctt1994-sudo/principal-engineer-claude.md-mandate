import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/.."); from claimalign import align
rows = json.load(open(HERE + "/scores_dev.json")); S = {(r["a"], r["b"]): r for r in rows}
nli = lambda p, h: S[p, h]["ab"] if (p, h) in S else S[h, p]["ba"]; sim = lambda a, b: S[a, b]["cos"]
for name, kw in (("rules", {}), ("hybrid", dict(nli=nli, similarity=sim))):
    out = [(r, align(r["a"], r["b"], **kw)) for r in rows]; ans = [x for x in out if x[1].label]; ok = sum(r["label"] == v.label for r, v in ans)
    print(f"{name}: {ok}/{len(out)} right, {len(out) - len(ans)} abstained")
    if name in sys.argv[1:]:
        for r, v in out:
            if v.label != r["label"]: print(f"  {r['label'][:10]:10} -> {str(v.label)[:10]:10} | {r['a']} | {r['b']} | {v.reasons[0][:70]}")
