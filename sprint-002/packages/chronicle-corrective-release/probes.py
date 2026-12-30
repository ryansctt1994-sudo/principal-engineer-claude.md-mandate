"""Executable probes for suspected Chronicle defects.

Usage: python3 probes.py DIR_CONTAINING_chronicle.py
C-04 (a race) has its own script, race_c04.py.
Each probe prints DEFECT (the bad behaviour occurred) or ok. Exit code = number of defects.
"""
import builtins, errno, os, sys, tempfile
sys.path.insert(0, os.path.abspath(sys.argv[1]))
import chronicle as C

D = tempfile.mkdtemp(prefix="chron-probe-")
_n = [0]
def newpath():
    _n[0] += 1
    return os.path.join(D, f"l{_n[0]}.jsonl")

def load_state(p):
    """(entries, verdict) of a fresh load; a crash on load is a verdict too."""
    try:
        c = C.Chronicle(p)
        return len(c.entries), c.verify()[0], c.verify()[1]
    except Exception as e:
        return None, False, f"load raised {type(e).__name__}: {e}"

class ShortWriteOnce:
    """Simulates ENOSPC: the first `keep` bytes land, then the write fails, once."""
    def __init__(self, keep): self.keep, self.armed = keep, True
    def __enter__(self):
        self.real = os.write; self.ropen = builtins.open
        outer = self
        class F:
            def __init__(s, f): s.f = f
            def __enter__(s): return s
            def __exit__(s, *a): s.f.close()
            def __getattr__(s, k): return getattr(s.f, k)
            def __iter__(s): return iter(s.f)
            def write(s, data):
                if outer.armed:
                    outer.armed = False
                    s.f.write(data[:outer.keep]); s.f.flush()
                    raise OSError(errno.ENOSPC, "No space left on device")
                return s.f.write(data)
        def fake_open(p, mode="r", *a, **k):
            f = outer.ropen(p, mode, *a, **k)
            return F(f) if "a" in mode else f
        def fake_write(fd, data):
            if outer.armed:
                outer.armed = False
                outer.real(fd, bytes(data)[:outer.keep])
                raise OSError(errno.ENOSPC, "No space left on device")
            return outer.real(fd, data)
        builtins.open, os.write = fake_open, fake_write
        return self
    def __exit__(self, *a): builtins.open, os.write = self.ropen, self.real

def p_enospc_then_append():
    p = newpath(); c = C.Chronicle(p); c.append({"n": 0})
    with ShortWriteOnce(20):
        try: c.append({"n": 1})
        except OSError: pass
        acked = 1
        try: c.append({"n": 2}); acked += 1        # space was freed; caller carries on
        except Exception: pass                      # refusing is acceptable
    n, ok, msg = load_state(p)
    return not (ok and n == acked), f"acknowledged={acked} reloaded={n} verify={ok} ({msg})"

def p_failed_append_in_memory():
    p = newpath(); c = C.Chronicle(p); c.append({"n": 0}); head = c.head()
    with ShortWriteOnce(0):
        try: c.append({"n": 1})
        except OSError: pass
        return c.head() != head, "head() after a failed append " + ("includes" if c.head()!=head else "excludes") + " the unwritten entry"

def p_two_writers():
    p = newpath(); a = C.Chronicle(p); a.append({"w": "a0"})
    acked = 1
    try:
        b = C.Chronicle(p)
        for w, x in ((a, "a1"), (b, "b1")):
            w.append({"w": x}); acked += 1
    except Exception: pass
    n, ok, msg = load_state(p)
    return not (ok and n == acked), f"acknowledged={acked} reloaded={n} verify={ok} ({msg})"

def p_int_keys():
    p = newpath(); c = C.Chronicle(p)
    try: c.append({"scores": {2: "a", 10: "b"}})
    except (TypeError, ValueError): return False, "refused at append"
    before = c.verify()[0]; n, ok, msg = load_state(p)
    return before and not ok, f"in memory={before}, after reload={ok} ({msg})"

def p_alias():
    c = C.Chronicle(); d = {"n": 1}; c.append(d); d["n"] = 2
    return not c.verify()[0], c.verify()[1]

def p_duplicate_key():
    p = newpath(); c = C.Chronicle(p); c.append({"amount": 100})
    s = open(p).read(); t = s.replace('{"amount": 100}', '{"amount": 999999, "amount": 100}').replace('{"amount":100}', '{"amount":999999,"amount":100}')
    assert s != t; open(p, "w").write(t)
    n, ok, msg = load_state(p)
    return ok, f"file now shows amount 999999 first; verify={ok} ({msg})"

def p_wrong_shape():
    """A complete but malformed line must be refused with ValueError (test T18)."""
    out = []
    for bad in ('{"index": 1}', "[]", '{"index":1,"timestamp":1,"payload":{},"prev_hash":"","hash":"","x":1}'):
        p = newpath(); C.Chronicle(p).append({"n": 0}); open(p, "a").write(bad + "\n")
        try: C.Chronicle(p); out.append("accepted")
        except ValueError: pass
        except Exception as e: out.append(type(e).__name__)
    return bool(out), "escaping exception types: " + str(out)

def p_dir_fsync():
    p = newpath(); synced = []; real = os.fsync
    def spy(fd): synced.append(os.readlink(f"/proc/self/fd/{fd}")); return real(fd)
    os.fsync = spy
    try: C.Chronicle(p).append({"n": 0})
    finally: os.fsync = real
    return D not in synced, "parent directory fsynced on creation: " + str(D in synced)

def p_old_anchor_growth():
    p = newpath(); c = C.Chronicle(p); c.append({"n": 0}); a = C.make_anchor(c); c.append({"n": 1})
    ok, msg = C.verify_against_anchor(c, a)
    if not ok and hasattr(C, "verify_extends_anchor"): ok, msg = C.verify_extends_anchor(c, a)
    return not ok, f"honest append after anchoring -> {ok}: {msg}"

PROBES = [("C-01 failed write then continued use", p_enospc_then_append),
          ("C-02 failed append stays in memory", p_failed_append_in_memory),
          ("C-03 two writers", p_two_writers),
          ("C-05 non-string dict keys", p_int_keys),
          ("C-06 duplicate-key tamper passes verify", p_duplicate_key),
          ("C-07 wrong-shape line escapes the ValueError contract", p_wrong_shape),
          ("C-08 directory entry not fsynced", p_dir_fsync),
          ("C-09 caller mutation alters history", p_alias),
          ("C-10 old anchor rejects honest growth", p_old_anchor_growth)]
if __name__ == "__main__":
    bad = 0
    for name, f in PROBES:
        d, msg = f(); bad += d
        print(f"{'DEFECT' if d else 'ok    '} {name}\n         {msg}")
    print(f"\n{bad} of {len(PROBES)} probes show a defect"); sys.exit(bad)
