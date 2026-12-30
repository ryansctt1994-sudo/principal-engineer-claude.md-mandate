"""FERRY's own file layout, written safely. Drop-in: same bytes, same methods.

Adds to v0.5: one writer at a time (flock), fsync before returning, objects that appear
whole or not at all, repair of a torn last line, and forget that cannot lose its receipt.
Every writer must use this class; v0.5 itself takes no lock."""
import contextlib, fcntl, os
from common import LedgerDamaged, SafeTrust, atomic_write, fsync_dir, make_dirs, sha256_bytes, strict_entry

class SafeFileLedger(SafeTrust):
    _depth = 0
    def __init__(self, root, human="Ryan"):
        super().__init__(root, human)
        if self.file.exists() and os.access(self.dir, os.W_OK):
            with self._locked(): pass                         # opening finishes what a crash interrupted
    def _ensure(self):
        if not self.objects.is_dir(): make_dirs(self.objects)
        if not self.file.exists():
            self.file.touch(); fsync_dir(self.dir)

    @contextlib.contextmanager
    def _locked(self):
        if self._depth: yield; return                        # already held by this object
        self._ensure()
        with open(self.dir / "lock", "a") as f:
            fcntl.flock(f, fcntl.LOCK_EX); self._depth = 1
            try:
                fsync_dir(self.dir); self._repair(); yield
            finally: self._depth = 0

    def _repair(self):
        """Drop a last line that a crash cut short. No append that returned can be affected,
        because the newline is synced before append returns."""
        data = self.file.read_bytes(); end = data.rfind(b"\n") + 1
        if end != len(data):
            with open(self.file, "r+b") as f: f.truncate(end); os.fsync(f.fileno())
        if b'"purged_objects"' in data:                       # a forget whose purge was cut short
            doomed = set()
            for e in self.entries(): doomed |= set(e.get("purged_objects", [])); doomed.discard(e.get("content_sha256"))
            left = [o for o in (self.objects / d for d in doomed) if o.exists()]
            for o in left: o.unlink()
            if left: fsync_dir(self.objects)

    def entries(self):
        if not self.file.exists(): return []
        data = self.file.read_bytes()
        try: text = data[:data.rfind(b"\n") + 1].decode()     # an unfinished last line is not an entry yet
        except UnicodeDecodeError as e: raise LedgerDamaged(str(e)) from None
        return [strict_entry(line) for line in text.split("\n") if line.strip()]

    def _append(self, entry, signer=None):
        with self._locked():
            size = self.file.stat().st_size
            try:
                entry = super()._append(entry, signer)
                with open(self.file, "rb") as f: os.fsync(f.fileno())
                return entry
            except BaseException:
                with open(self.file, "r+b") as f: f.truncate(size); os.fsync(f.fileno())
                raise

    def record(self, *a, **k):
        with self._locked(): return super().record(*a, **k)
    def _save_trust(self, *a, **k):
        with self._locked(): super()._save_trust(*a, **k)
    def trust_sign(self, *a, **k):
        with self._locked(): return super().trust_sign(*a, **k)

    def _store_object(self, data):
        digest = sha256_bytes(data); path = self.objects / digest; self._ensure()
        if not path.exists() or path.read_bytes() != data: atomic_write(path, data)   # also repairs a damaged one
        return digest

    def forget_line(self, path, needle, origin, when=None):
        def holders(n): return [o.name for o in sorted(self.objects.iterdir()) if n in o.read_bytes()]
        def purge(e):
            for d in e["purged_objects"]: (self.objects / d).unlink(missing_ok=True)
            fsync_dir(self.objects)
        def append(e, data): self._store_object(data); return self._append(e, signer=origin)
        with self._locked(): return self._forget(path, needle, origin, when, holders, purge, append)
