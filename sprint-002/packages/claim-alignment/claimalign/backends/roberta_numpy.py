"""roberta-large-mnli (or any RoBERTa sequence classifier in the same file format) in NumPy.
Needs numpy and tokenizers, no PyTorch. The checkpoint is a pickle, so it is read with an
unpickler that can build only dictionaries and tensors."""
from __future__ import annotations
import collections, json, math, pickle
import numpy as np

class _Storage:
    def __init__(self, key, dtype, n): self.key, self.dtype, self.n, self.data = key, dtype, n, None
class _Tensor:
    def __init__(self, storage, offset, size, stride): self.s, self.offset, self.size, self.stride = storage, offset, size, stride
    def array(self):
        a = self.s.data; k = a.itemsize
        return np.lib.stride_tricks.as_strided(a[self.offset:], self.size, [x * k for x in self.stride]).copy() if self.size else a[self.offset]
_DTYPES = {"FloatStorage": np.float32, "LongStorage": np.int64, "HalfStorage": np.float16}

class _Unpickler(pickle.Unpickler):
    storages: dict
    def find_class(self, module, name):
        if (module, name) == ("collections", "OrderedDict"): return collections.OrderedDict
        if (module, name) == ("torch._utils", "_rebuild_tensor_v2"): return lambda s, off, size, stride, *_: _Tensor(s, off, size, stride)
        if module == "torch" and name in _DTYPES: return _DTYPES[name]
        raise pickle.UnpicklingError(f"refusing to load {module}.{name}")
    def persistent_load(self, pid):
        kind, dtype, key, _device, n, *_ = pid
        if kind != "storage": raise pickle.UnpicklingError(f"unknown persistent id {kind!r}")
        return self.storages.setdefault(key, _Storage(key, dtype, n))

def load_state_dict(path: str) -> dict[str, np.ndarray]:
    """Read a PyTorch checkpoint in the pre-1.6 format."""
    with open(path, "rb") as f:
        def load(storages=None): u = _Unpickler(f); u.storages = {} if storages is None else storages; return u.load()
        if load() != 0x1950A86A20F9469CFC6C: raise ValueError("not a pre-1.6 PyTorch checkpoint")
        load(); load(); storages: dict = {}; state = load(storages); order = load()
        for key in order:
            s = storages[key]; n = int(np.fromfile(f, np.int64, 1)[0])
            if n != s.n: raise ValueError("storage size mismatch")
            s.data = np.fromfile(f, s.dtype, n)
    return {k: v.array() for k, v in state.items()}

def _norm(x, w, b, eps=1e-5): m = x.mean(-1, keepdims=True); return (x - m) / np.sqrt(((x - m) ** 2).mean(-1, keepdims=True) + eps) * w + b
def _softmax(x): e = np.exp(x - x.max(-1, keepdims=True)); return e / e.sum(-1, keepdims=True)
def _gelu(x):                                                 # x * Phi(x); erf by Abramowitz & Stegun 7.1.26, error < 1.5e-7
    z = np.abs(x) * np.float32(1 / math.sqrt(2)); t = 1 / (1 + np.float32(.3275911) * z)
    e = 1 - t * (.254829592 + t * (-.284496736 + t * (1.421413741 + t * (-1.453152027 + t * np.float32(1.061405429))))) * np.exp(-z * z)
    return x * .5 * (1 + np.copysign(e, x))

class RobertaNLI:
    def __init__(self, directory: str):
        from tokenizers import Tokenizer, models, pre_tokenizers
        cfg = json.load(open(directory + "/config.json")); self.heads, self.layers = cfg["num_attention_heads"], cfg["num_hidden_layers"]
        self.labels = [cfg["id2label"][str(i)].lower() for i in range(len(cfg["id2label"]))]; self.max_len = cfg["max_position_embeddings"] - 2
        merges = [tuple(l.split()) for l in open(directory + "/merges.txt", encoding="utf-8").read().split("\n")[1:] if l]
        self.tok = Tokenizer(models.BPE(vocab=json.load(open(directory + "/vocab.json", encoding="utf-8")), merges=merges)); self.tok.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False); self.w = {k.removeprefix("roberta."): v.astype(np.float32) for k, v in load_state_dict(directory + "/pytorch_model.bin").items()}

    def _dense(self, name, x): return x @ self.w[name + ".weight"].T + self.w[name + ".bias"]
    def probabilities(self, premise: str, hypothesis: str) -> dict[str, float]:
        a, b = self.tok.encode(premise).ids, self.tok.encode(hypothesis).ids
        ids = [0, *a, 2, 2, *b, 2]; w = self.w; n = len(ids)
        if n > self.max_len: raise ValueError(f"the pair has {n} tokens; this model reads {self.max_len}")
        x = w["embeddings.word_embeddings.weight"][ids] + w["embeddings.position_embeddings.weight"][2:n + 2] + w["embeddings.token_type_embeddings.weight"][0]
        x = _norm(x, w["embeddings.LayerNorm.weight"], w["embeddings.LayerNorm.bias"]); d = x.shape[-1] // self.heads
        for i in range(self.layers):
            p = f"encoder.layer.{i}."; q, k, v = (self._dense(p + "attention.self." + s, x).reshape(n, self.heads, d).transpose(1, 0, 2) for s in ("query", "key", "value"))
            h = (_softmax(q @ k.transpose(0, 2, 1) / math.sqrt(d)) @ v).transpose(1, 0, 2).reshape(n, -1)
            x = _norm(x + self._dense(p + "attention.output.dense", h), w[p + "attention.output.LayerNorm.weight"], w[p + "attention.output.LayerNorm.bias"])
            x = _norm(x + self._dense(p + "output.dense", _gelu(self._dense(p + "intermediate.dense", x))), w[p + "output.LayerNorm.weight"], w[p + "output.LayerNorm.bias"])
        return dict(zip(self.labels, map(float, _softmax(self._dense("classifier.out_proj", np.tanh(self._dense("classifier.dense", x[0])))))))
