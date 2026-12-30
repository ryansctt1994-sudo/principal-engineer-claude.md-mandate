"""Sentence embeddings from all-MiniLM-L6-v2 in ONNX form. Needs numpy, onnxruntime, tokenizers."""
import numpy as np
class MiniLM:
    def __init__(self, directory: str):
        import onnxruntime as ort; from tokenizers import Tokenizer
        self.tok = Tokenizer.from_file(directory + "/tokenizer.json"); self.tok.enable_truncation(256); self.tok.no_padding(); self.s = ort.InferenceSession(directory + "/model.onnx", providers=["CPUExecutionProvider"])
    def embed(self, text: str) -> np.ndarray:
        e = self.tok.encode(text); ids = np.array([e.ids], np.int64); mask = np.ones_like(ids); out = self.s.run(None, {"input_ids": ids, "attention_mask": mask, "token_type_ids": np.zeros_like(ids)})[0][0]
        v = out.mean(0); return v / np.linalg.norm(v)
    def similarity(self, a: str, b: str) -> float: return float(self.embed(a) @ self.embed(b))
