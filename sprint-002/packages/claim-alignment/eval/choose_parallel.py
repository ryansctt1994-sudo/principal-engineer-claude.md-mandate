"""How align()'s `parallel` threshold was chosen: the development set and 300 pairs from SciFact's
training split (100 per label, seed 1). Never the held-out set or SciFact dev.
Needs SciFact's text, not the models: SCIFACT_DIR=.../data python3 eval/choose_parallel.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + "/..", HERE]; sys.dont_write_bytecode = True
from claimalign import align
from score_models import scifact
load = lambda name: json.load(open(f"{HERE}/scores_{name}.json"))
def label(r, t): return align(r["a"], r["b"], lambda p, h: r["ab"] if p == r["a"] else r["ba"], lambda a, b: r["cos"], parallel=t).label
text = {i: (a, b) for a, b, _, i in scifact(os.environ["SCIFACT_DIR"], "train")}; train = load("scifact_train"); dev = load("dev")
for r in train: r["a"], r["b"] = text[r["id"]]
print("parallel   dev accuracy   SciFact train: contradiction precision / recall   contradictions explained away by a cue")
for t in (0, .1, .15, .2, .25, .3, .4):
    d = sum(label(r, t) == r["label"] for r in dev) / len(dev); p = [(r["label"], label(r, t)) for r in train]; said = [y for y, x in p if x == "contradictory"]; hit = said.count("CONTRADICT")
    print(f"{t:8}{100 * d:14.0f}%{100 * hit / max(1, len(said)):42.0f} / {hit:<3}{sum(y == 'CONTRADICT' and x in ('conditional', 'different_scope', 'revised') for y, x in p):30}")
