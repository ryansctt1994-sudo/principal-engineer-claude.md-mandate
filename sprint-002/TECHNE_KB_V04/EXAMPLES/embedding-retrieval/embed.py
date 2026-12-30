"""Compute cosines.json once. Needs numpy, onnxruntime, tokenizers and the model directory; scoring needs none of them.
Usage: python3 embed.py MODEL_DIR   (all-MiniLM-L6-v2 in ONNX form, archive sha256 913d7300ceae3b2dbc2c50d1de4baacab4be7b9380491c27fab7418616a16ec3)"""
import json, sys
import numpy as np, onnxruntime as ort
from tokenizers import Tokenizer
from score import paragraphs, corpus, queries
tok = Tokenizer.from_file(sys.argv[1] + "/tokenizer.json"); tok.enable_truncation(256); tok.no_padding(); s = ort.InferenceSession(sys.argv[1] + "/model.onnx", providers=["CPUExecutionProvider"])
def embed(text):
    e = tok.encode(text); ids = np.array([e.ids], np.int64); v = s.run(None, {"input_ids": ids, "attention_mask": np.ones_like(ids), "token_type_ids": np.zeros_like(ids)})[0][0].mean(0)
    return v / np.linalg.norm(v)
docs = corpus(); cards = [embed(t) for t in docs.values()]; paras = [[embed(p) for p in paragraphs(t)] for t in docs.values()]; qs = {q["id"]: embed(q["query"]) for q in queries()}
out = {"card": {i: [round(float(v @ c), 6) for c in cards] for i, v in qs.items()}, "paragraph": {i: [round(max(float(v @ p) for p in ps), 6) for ps in paras] for i, v in qs.items()}}   # cards in sorted order
with open("cosines.json", "w") as f: json.dump(out, f, separators=(",", ":"))
