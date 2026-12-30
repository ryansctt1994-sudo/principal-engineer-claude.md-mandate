"""The full method. Run: python3 examples/with_models.py MODELS_DIR   (after fetch_models.py MODELS_DIR)"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from claimalign import align
from claimalign.backends.minilm_onnx import MiniLM
from claimalign.backends.roberta_numpy import RobertaNLI

if __name__ == "__main__":
    nli, emb = RobertaNLI(sys.argv[1] + "/mnli"), MiniLM(sys.argv[1] + "/minilm/onnx")
    for a, b in [("The reaction is exothermic.", "The reaction absorbs heat from its surroundings."),
                 ("Every write is synced before the call returns.", "The call can return before the data is on disk."),
                 ("Mean rainfall was 1.2 m.", "Mean rainfall was 1200 mm.")]:
        v = align(a, b, nli.probabilities, emb.similarity)
        print(f"{str(v.label):16}{a} | {b}\n{'':16}{'; '.join(v.reasons)}   P(contradiction) {v.signals['contradiction']:.2f}")
