"""Eight tiny persistence schemes with known verdicts: the simulator's own regression test,
and the shortest examples of a target. Each keeps a list of numbers."""
import json, os
from crashsim import Spec

def sync_dir(d):
    fd = os.open(d, os.O_RDONLY); os.fsync(fd); os.close(fd)

class Log:
    """Append one line per step."""
    def __init__(self, d, sync=True, names=True, sub=False, parents=True):
        self.sync = sync
        if sub:
            if not os.path.isdir(d + "/s"): os.mkdir(d + "/s")
            if parents: sync_dir(d)
            d += "/s"
        self.path = d + "/log"; self.f = open(self.path, "ab", buffering=0)
        if names: sync_dir(d)
        good = self.lines()[1]
        if good != os.path.getsize(self.path): self.f.truncate(good); os.fsync(self.f.fileno())
    def lines(self):
        with open(self.path, "rb") as f: b = f.read()
        end = b.rfind(b"\n") + 1; return b[:end], end
    def step(self, xs):
        self.f.write(b"".join(b"%d\n" % x for x in xs))
        if self.sync: os.fsync(self.f.fileno())
    def read(self): return [int(x) for x in self.lines()[0].split()]
    def close(self): self.f.close()

class Replace:
    """Rewrite the whole list each step and rename it into place."""
    def __init__(self, d, data=True, names=True): self.d, self.path, self.data, self.names = d, d + "/state", data, names
    def read(self):
        if not os.path.exists(self.path): return []
        with open(self.path) as f: return json.load(f)
    def step(self, xs):
        with open(self.path + ".tmp", "w") as f:
            json.dump(self.read() + xs, f); f.flush()
            if self.data: os.fsync(f.fileno())
        os.replace(self.path + ".tmp", self.path)
        if self.names: sync_dir(self.d)
    def close(self): pass

S, X = [[1], [2], [3], [4]], [5]
def spec(cls, expect, **k): return Spec(lambda d: cls(d, **k), S, X, expect=expect)
TARGETS = {
    "append, fsync file and directory": spec(Log, "safe"),
    "append without fsync": spec(Log, "unsafe", sync=False),
    "append, new file's directory not synced": spec(Log, "unsafe", names=False),
    "append in new subdirectory, all synced": spec(Log, "safe", sub=True),
    "append in new subdirectory, parent not synced": spec(Log, "unsafe", sub=True, parents=False),
    "replace by rename, all synced": spec(Replace, "safe"),
    "replace by rename, data not synced": spec(Replace, "unsafe", data=False),
    "replace by rename, directory not synced": spec(Replace, "unsafe", names=False),
}
