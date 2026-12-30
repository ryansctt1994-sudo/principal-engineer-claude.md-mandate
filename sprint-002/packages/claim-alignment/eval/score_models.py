"""Run the two models once over every evaluation pair and store the raw scores, so that the
evaluation itself needs no model. Usage: score_models.py MNLI_DIR MINILM_DIR SCIFACT_DATA_DIR CATHEDRAL_PACKET_JSON [SET ...]"""
import json, os, re, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/..")
def tsv(name): return [l.rstrip("\n").split("\t") for l in open(f"{HERE}/../data/{name}.tsv")]
def scifact(d, split="dev"):
    """(evidence, claim, label). SUPPORT/CONTRADICT: the first annotated rationale. NEI: the sentence of
    the cited abstract that shares most words with the claim."""
    corpus = {str(x["doc_id"]): x for x in map(json.loads, open(d + "/corpus.jsonl"))}; words = lambda t: set(re.findall(r"[a-z0-9]{3,}", t.lower())); out = []
    for c in map(json.loads, open(f"{d}/claims_{split}.jsonl")):
        for doc, ev in c["evidence"].items(): out.append((" ".join(corpus[doc]["abstract"][i].strip() for i in ev[0]["sentences"]), c["claim"], ev[0]["label"], f"{c['id']}/{doc}"))
        if not c["evidence"]: doc = str(c["cited_doc_ids"][0]); out.append((max(corpus[doc]["abstract"], key=lambda s: (len(words(s) & words(c["claim"])), s)).strip(), c["claim"], "NEI", f"{c['id']}/{doc}"))
    return out
if __name__ == "__main__":
    from claimalign.backends.minilm_onnx import MiniLM
    from claimalign.backends.roberta_numpy import RobertaNLI
    nli, emb = RobertaNLI(sys.argv[1]), MiniLM(sys.argv[2]); out = {}
    for p, h in (("A man is sleeping.", "A man is awake."), ("A man is playing a guitar on stage.", "A man is making music."), ("A man is playing a guitar.", "The man is famous.")): print(p, "|", h, {k: round(v, 3) for k, v in nli.probabilities(p, h).items()}, flush=True)
    packet = json.load(open(sys.argv[4])); cath = [["", *[x["text"] for x in c["claims"][:2]]] for c in packet["clusters"] if len(c["claims"]) > 1]
    sets = {"dev": tsv("dev"), "heldout": tsv("heldout"), "cathedral": cath, "scifact": [[l, a, b, i] for a, b, l, i in scifact(sys.argv[3])]}
    for name in sys.argv[5:] or sets:
        rows = sets[name]
        t = time.time(); out = []
        for r in rows:
            f = nli.probabilities(r[1], r[2]); g = nli.probabilities(r[2], r[1])
            rec = {"label": r[0], "ab": f, "ba": g, "cos": emb.similarity(r[1], r[2])}
            rec.update({"id": r[3]} if name == "scifact" else {"a": r[1], "b": r[2]}); out.append(rec)
        json.dump(out, open(f"{HERE}/scores_{name}.json", "w"), indent=0); print(name, len(out), f"{time.time() - t:.0f}s", flush=True)
