"""Shared by both storage candidates. FERRY v0.5 must be importable (on sys.path)."""
import json, os, tempfile
from datetime import datetime, timezone
from pathlib import Path
from provenance_ledger import Ledger, LedgerError, sha256_bytes

class LedgerDamaged(LedgerError): """Stored entries cannot be read as FERRY entries."""

def fsync_dir(path):
    fd = os.open(path, os.O_RDONLY)
    try: os.fsync(fd)
    finally: os.close(fd)

def make_dirs(path: Path):
    """mkdir -p whose new names survive a power cut."""
    if not path.is_dir():
        make_dirs(path.parent); path.mkdir(exist_ok=True)
    fsync_dir(path.parent)

def prepare(path: Path, data: bytes) -> str:
    """Write data beside path, durably. Finish with commit() or discard with os.unlink()."""
    fd, tmp = tempfile.mkstemp(prefix=".tmp-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as f: f.write(data); f.flush(); os.fsync(f.fileno())
        if path.exists(): os.chmod(tmp, path.stat().st_mode & 0o777)
        return tmp
    except BaseException: os.unlink(tmp); raise

def commit(tmp: str, path: Path): os.replace(tmp, path); fsync_dir(path.parent)
def atomic_write(path: Path, data: bytes): commit(prepare(path, data), path)

def strict_entry(line: str) -> dict:
    """Parse one stored entry; refuse duplicate keys, which json.loads would silently merge."""
    def pairs(p):
        if len({k for k, _ in p}) != len(p): raise LedgerDamaged("entry has duplicate keys")
        return dict(p)
    try: e = json.loads(line, object_pairs_hook=pairs)
    except ValueError as x: raise LedgerDamaged(f"unreadable entry: {x}") from None
    if not isinstance(e, dict) or "entry_hash" not in e: raise LedgerDamaged("not a ledger entry")
    return e

class SafeTrust(Ledger):
    """Trust policy writes that are atomic and durable. Same rules, same file."""
    def _save_trust(self, cfg, bump=False): self._replacing(lambda: super(SafeTrust, self)._save_trust(cfg, bump))
    def trust_sign(self, lane=None): return self._replacing(lambda: super(SafeTrust, self).trust_sign(lane))
    def _replacing(self, fn):
        """v0.5 writes trust.json in place. Let it write to a scratch name, then swap that in."""
        real = self.trust_file; self._ensure()
        staged = real.with_name(f".trust-{os.getpid()}.json")
        if real.exists(): staged.write_bytes(real.read_bytes())
        self.trust_file = staged
        try: out = fn(); data = staged.read_bytes()
        finally: self.trust_file = real; staged.unlink(missing_ok=True)
        history = self.dir / "trust-history"
        if history.is_dir():
            for f in history.iterdir():
                with open(f, "rb") as h: os.fsync(h.fileno())
            fsync_dir(history); fsync_dir(self.dir)
        atomic_write(real, data); return out

    def _check_can_append(self, origin, signer):
        """The refusals _append() makes, made before anything is destroyed."""
        problems = self.trust_verify()
        if problems: raise LedgerError("TRUST_POLICY_INVALID: " + "; ".join(problems))
        signer, seed = self._resolve_signer(origin, signer)
        if seed is None and self.trust().get("signed_mode") == "required":
            raise LedgerError(f"SIGNED_MODE_REQUIRED: no signing key for signer {signer!r}; refusing unsigned entry")

    def _forget(self, path, needle, origin, when, holders, purge, append):
        """Order: check, stage the new file, commit tombstone, purge, swap the file in.
        A crash can leave the old file in place (audit flags it; run forget again), never a
        silent removal."""
        path = Path(path); rel = str(path.relative_to(self.root)) if path.is_relative_to(self.root) else str(path)
        lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
        kept = [x for x in lines if needle not in x]; removed = [x.rstrip("\n") for x in lines if needle in x]
        if not removed: raise LedgerError(f"forget: needle not found in {rel}")
        self._check_can_append(origin, origin)
        data = "".join(kept).encode(); staged = prepare(path, data)
        try:
            entry = append({"kind": "forget", "path": rel, "origin": origin, "authority": "assertion", "receipt": None,
                "note": f"selective forget of {len(removed)} line(s)", "when": when or datetime.now(timezone.utc).isoformat(),
                "content_sha256": sha256_bytes(data), "bytes": len(data), "prev_content_sha256": None, "added_lines": [],
                "removed_lines": removed, "purged_objects": holders(needle.encode()), "benign_lines_preserved": len(kept)}, data)
        except BaseException: os.unlink(staged); raise
        purge(entry); commit(staged, path); return entry
