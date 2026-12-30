"""Score the frozen comparison from stored vectors. Standard library only: python3 score.py"""
import importlib.util, json, random, re, statistics, zipfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; PILOT = HERE.parent / "retrieval-check"
_s = importlib.util.spec_from_file_location("pilot_retrieval", PILOT / "retrieval.py"); pilot = importlib.util.module_from_spec(_s); _s.loader.exec_module(pilot)

def corpus():
    with zipfile.ZipFile(PILOT / "corpus_v02.zip") as z: return {n: z.read(n).decode() for n in sorted(z.namelist())}
def queries(): return json.loads((PILOT / "queries.json").read_text()) + json.loads((HERE / "plain_queries.json").read_text())
def paragraphs(text): return [p.strip() for p in re.split(r"\n\s*\n", text) if len(p.strip()) >= 20]
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def ranked(scores): return sorted(scores, key=lambda k: (-scores[k], k))
def rank_all(q, docs, vec):
    """{method: (ranking, top score)}"""
    v = vec["queries"][q["id"]]; lex = pilot.bm25(q["query"], docs); card = {k: dot(v, d) for k, d in vec["cards"].items()}; para = {k: max(dot(v, p) for p in ps) for k, ps in vec["paragraphs"].items()}
    fused = pilot.fuse(pilot.ordered(lex), ranked(para)); fs = 1 / (60 + pilot.ordered(lex).index(fused[0]) + 1) if fused[0] in pilot.ordered(lex) else 0
    return {"lexical": (pilot.ordered(lex), max(lex.values())), "embedding, card": (ranked(card), max(card.values())), "embedding, paragraph": (ranked(para), max(para.values())),
            "hybrid": (fused, fs + 1 / (60 + ranked(para).index(fused[0]) + 1))}
def separation(pos, neg): return sum((p > n) + (p == n) / 2 for p in pos for n in neg) / (len(pos) * len(neg))
def interval(diffs, n=10_000):
    r = random.Random(1); m = sorted(statistics.mean(r.choices(diffs, k=len(diffs))) for _ in range(n)); return m[int(.025 * n)], m[int(.975 * n)]
def run():
    docs, vec, qs = corpus(), json.loads((HERE / "vectors.json").read_text()), queries(); per = {q["id"]: rank_all(q, docs, vec) for q in qs}; rows, summary = [], {}
    for name, prefix in (("original", "R"), ("plain", "P")):
        pos = [q for q in qs if q["id"][0] == prefix]; neg = [q for q in qs if q["id"][0] == "N"]; base = [pilot.score_rank(q["relevant"], per[q["id"]]["lexical"][0][:5])["recall"] for q in pos]
        for m in per["R01"]:
            s = [pilot.score_rank(q["relevant"], per[q["id"]][m][0][:5]) for q in pos]; d = [x["recall"] - b for x, b in zip(s, base)]; lo, hi = interval(d)
            summary[f"{name} | {m}"] = {"recall@5": statistics.mean(x["recall"] for x in s), "MRR@5": statistics.mean(x["rr"] for x in s), "hit@5": statistics.mean(x["hit"] for x in s), "recall minus lexical": statistics.mean(d), "95% interval": [lo, hi],
                                       "tells real from no-record queries": separation([per[q["id"]][m][1] for q in pos], [per[q["id"]][m][1] for q in neg])}
            rows += [{"id": q["id"], "method": m, "top5": per[q["id"]][m][0][:5], "recall": x["recall"]} for q, x in zip(pos, s)]
    return {"cards": len(docs), "summary": summary, "rows": rows}
if __name__ == "__main__":
    r = run(); (HERE / "results.json").write_text(json.dumps(r, indent=1) + "\n"); print(f"{r['cards']} cards, 20 queries per set, 6 no-record queries\n{'':34}{'recall@5':>9}{'MRR@5':>7}{'hit@5':>7}{'minus lexical (95%)':>26}{'separation':>12}")
    for k, v in r["summary"].items(): print(f"{k:34}{v['recall@5']:9.3f}{v['MRR@5']:7.3f}{v['hit@5']:7.2f}{v['recall minus lexical']:+11.3f} ({v['95% interval'][0]:+.3f} to {v['95% interval'][1]:+.3f}){v['tells real from no-record queries']:9.2f}")
