"""Download the two optional models (1.5 GB) and check their hashes. Usage: python3 fetch_models.py DIR
Files already present with the right hash are kept. Writes DIR/mnli and DIR/minilm/onnx."""
import hashlib, os, sys, tarfile, urllib.request
HF = "https://s3.amazonaws.com/models.huggingface.co/bert/roberta-large-mnli-"
FILES = [("mnli/" + n, HF + n, h) for n, h in (
    ("config.json", "8257a87d5b4677a17c727ffcd4d1bbc9f0dd4b6ec4e0e2a5af30f94a5e253464"), ("vocab.json", "9e7f63c2d15d666b52e21d250d2e513b87c9b713cfa6987a82ed89e5e6e50655"),
    ("merges.txt", "1ce1664773c50f3e0cc8842619a93edc4624525b728b188a9e0be33b7726adc5"), ("pytorch_model.bin", "5a7be848f7dd81983947515b3209f9b4960d06eac3dde368b1aa7a4b8c0b08b7"))]
FILES.append(("minilm/onnx.tar.gz", "https://chroma-onnx-models.s3.amazonaws.com/all-MiniLM-L6-v2/onnx.tar.gz", "913d7300ceae3b2dbc2c50d1de4baacab4be7b9380491c27fab7418616a16ec3"))
MEMBERS = ("onnx/model.onnx", "onnx/tokenizer.json", "onnx/config.json")

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while b := f.read(1 << 20): h.update(b)
    return h.hexdigest()
def main(root):
    for name, url, want in FILES:
        path = os.path.join(root, name); os.makedirs(os.path.dirname(path), exist_ok=True)
        if os.path.exists(path) and sha256(path) == want: print("present   ", name); continue
        urllib.request.urlretrieve(url, path + ".part")
        if (got := sha256(path + ".part")) != want: os.unlink(path + ".part"); sys.exit(f"{name}: sha256 is {got}, expected {want}; file removed")
        os.replace(path + ".part", path); print("downloaded", name)
    with tarfile.open(os.path.join(root, "minilm/onnx.tar.gz")) as t:
        for m in MEMBERS:                                       # named members only, read as plain bytes
            out = os.path.join(root, "minilm", m); os.makedirs(os.path.dirname(out), exist_ok=True)
            with open(out, "wb") as f: f.write(t.extractfile(m).read())
if __name__ == "__main__": main(sys.argv[1])
