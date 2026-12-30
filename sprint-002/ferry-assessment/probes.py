"""Executable checks of FERRY Ledger behaviour. Usage: python3 probes.py FERRY_DIR
Each probe prints DEFECT when the described problem happens, ok when it does not.
Everything runs in temporary directories; FERRY_DIR is only imported from."""
import hashlib, json, os, secrets, subprocess, sys, tempfile, time, zipfile
from pathlib import Path
SRC = os.path.abspath(sys.argv[1]); sys.path.insert(0, SRC); sys.dont_write_bytecode = True; os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
import ed25519_pure as ed, evidence_package as ep, ferry_ledger as fl, provenance_ledger as pl
L, E = pl.Ledger, pl.LedgerError
PROBES = []
def probe(ident, severity, text):
    def deco(f): PROBES.append((ident, severity, text, f)); return f
    return deco
def allproblems(l): return l.verify() + l.verify_signatures() + l.trust_verify()
def f(root, text="- one line of memory\n", name="MEMORY.md"):
    p = Path(root) / name; p.write_text(text); return p
def signed(root):
    l = L(root); l.lane_keygen("Ryan", "ruled"); l.lane_keygen("Kai", "verified"); l.trust_sign(); return l
def package(root):
    a, b = f(root, "- The suite passed 146/146 tests in the lane run today.\n", "claude.md"), f(root, "- The suite passed 140/146 tests in the lane run today.\n", "kai.md")
    l = signed(root); fl.run(root, [("Claude", a), ("Kai", b)], Path("packet.md"), Path(root) / "packet.json")
    later = l.record(f(root, "- Retracted: the 146/146 run used stale fixtures.\n", "RETRACTION.md"), origin="Kai", authority="reported")
    out = Path(root) / "evidence.zip"
    ep.export_package(root, [("Claude", a), ("Kai", b)], Path(root) / "packet.md", Path(root) / "packet.json", out)
    return l, out, later
def rezip(src, dst, change):
    with zipfile.ZipFile(src) as z: files = {n: z.read(n) for n in z.namelist()}
    change(files); files.pop("MANIFEST.sha256", None)
    files["MANIFEST.sha256"] = "".join(f"{hashlib.sha256(d).hexdigest()}  {n}\n" for n, d in sorted(files.items())).encode()
    with zipfile.ZipFile(dst, "w") as z:
        for n, d in files.items(): z.writestr(n, d)
    return ep.verify_package(dst)

@probe("F-01", "High", "two concurrent writers fork the chain; the ledger can never be exported again")
def _(r):
    code = ("import sys,time;sys.path.insert(0,sys.argv[1]);from provenance_ledger import Ledger;from pathlib import Path\n"
            "l=Ledger(Path(sys.argv[2]));time.sleep(max(0,float(sys.argv[4])-time.time()))\nfor i in range(60): l.record(Path(sys.argv[2])/sys.argv[3],origin=sys.argv[3])")
    for attempt in range(8):                                             # a race: one attempt can miss it
        d = Path(r) / str(attempt); d.mkdir(); f(d, "a\n", "A"); f(d, "b\n", "B"); at = str(time.time() + .5)
        for p in [subprocess.Popen([sys.executable, "-c", code, SRC, str(d), n, at], stderr=subprocess.DEVNULL) for n in "AB"]: p.wait()
        l = L(d); bad = l.verify()
        if bad: return f"attempt {attempt + 1}: {len(l.entries())} entries, {len(bad)} problems, first: {bad[0]}"

@probe("F-02", "High", "forget-line deletes the text and its stored copies, then refuses to record that it did")
def _(r):
    l = signed(r); p = f(r, "- keep\n- poison\n"); l.record(p, origin="Kai")
    l.trust_add_lane("Gemini", ed.public_key(b"g" * 32).hex())      # documented state: a changed policy waits for a new signature
    try: l.forget_line(p, "poison", origin="Kai")
    except E as e:
        gone = "poison" not in p.read_text(); n = len(l.entries())
        return gone and f"refused with {str(e)[:40]!r}, but the line is gone, {n} entry, verify: {l.verify()}"

@probe("F-03", "High", "a forged anchor is accepted when it names its signer 'ledger', so a cut-down package verifies")
def _(r):
    _, out, later = package(r); seed = secrets.token_bytes(32)
    def change(files):
        lines = files[".provenance/ledger.jsonl"].splitlines(keepends=True); last = json.loads(lines[-2])
        files[".provenance/ledger.jsonl"] = b"".join(lines[:-1])                                             # drop the retraction
        files["classification.json"] = json.dumps(json.loads(files["classification.json"])[:-1]).encode()
        a = json.loads(files["anchor.json"]); a.update(seq=last["seq"], head_hash=last["entry_hash"], signer="ledger", signer_pub=ed.public_key(seed).hex())
        a["signature"] = ed.sign(seed, L._anchor_payload(a)).hex(); files["anchor.json"] = json.dumps(a).encode()
    res = rezip(out, Path(r) / "forged.zip", change); return res["ok"] and "retraction entry removed, package reports ok: true"

@probe("F-04", "High", "removing anchor.json from a package is not reported, so the same cut needs no forgery")
def _(r):
    _, out, _x = package(r)
    def change(files):
        files[".provenance/ledger.jsonl"] = b"".join(files[".provenance/ledger.jsonl"].splitlines(keepends=True)[:-1]); del files["anchor.json"], files["classification.json"]
    res = rezip(out, Path(r) / "cut.zip", change); return res["ok"] and "retraction entry and anchor removed, package reports ok: true"

@probe("F-05", "High", "deleting trust.json lifts every cap and is not reported")
def _(r):
    l = signed(r); l.record(f(r), origin="Kai", authority="reported"); l.trust_file.unlink(); before = allproblems(l)
    l.record(f(r, "- x\n"), origin="Stranger", authority="verified", receipt="made-up")
    return not before and f"no problem reported; then an unknown lane recorded at 'verified' ({len(l.entries())} entries)"

@probe("F-06", "Medium", "an older signed trust policy can be put back without being reported")
def _(r):
    l = signed(r); old = l.trust_file.read_bytes(); l.trust_add_lane("Kai", l.trust()["lanes"]["Kai"]["pubkey"], "assertion", "local"); l.trust_sign()
    l.record(f(r), origin="Kai", authority="assertion"); new = l.trust()["policy_version"]; l.trust_file.write_bytes(old)
    l.record(f(r, "- y\n"), origin="Kai", authority="verified", receipt="abc.md"); bad = allproblems(l)
    return not bad and f"policy went v{new} -> v{l.trust()['policy_version']}; the lifted cap was used; no problem reported"

@probe("F-07", "Medium", "a crash while storing an object leaves it damaged for good; recording again does not repair it")
def _(r):
    l = L(r); p = f(r, "hello world\n" * 50); d = hashlib.sha256(p.read_bytes()).hexdigest(); l._ensure(); (l.objects / d).write_bytes(p.read_bytes()[:100])  # what a kill mid-write leaves
    l.record(p, origin="Kai"); bad = l.verify(); return bad and f"record succeeded, then verify says {bad[0]!r}"

@probe("F-08", "Medium", "a torn last line makes every command fail with a raw JSON error")
def _(r):
    l = L(r); l.record(f(r), origin="Kai"); b = l.file.read_bytes(); l.file.write_bytes(b + b[:80])
    try: l.verify()
    except E: return None
    except ValueError as e: return f"{type(e).__name__}: {e}"

@probe("F-09", "Medium", "an entry edited by adding a duplicate JSON key still verifies")
def _(r):
    l = L(r); l.record(f(r), origin="Kai"); t = l.file.read_text(); l.file.write_text(t.replace('"origin": "Kai"', '"origin": "Ryan", "origin": "Kai"')); return not l.verify() and "the file now also says origin Ryan; verify reports nothing"

@probe("F-10", "Medium", "forgotten text stays readable in the ledger and in exported packages")
def _(r):
    l = L(r); p = f(r, "- keep\n"); l.record(p, origin="Kai"); p.write_text("- keep\n- token=hunter2\n"); l.record(p, origin="Kai"); l.forget_line(p, "hunter2", origin="Kai")
    return "hunter2" in l.file.read_text() and f"{l.file.read_text().count('hunter2')} copies left in ledger.jsonl"

@probe("F-11", "Medium", "ferry_ledger with a repeated label silently drops the first input's claims")
def _(r):
    a, b = f(r, "- The first input says 11 of 12 checks passed on Monday.\n", "a.md"), f(r, "- The second input is about something else entirely, 40 units.\n", "b.md")
    k = fl.run(r, [("Kai", a), ("Kai", b)], Path("packet.md"))["packet"]; texts = [c["text"] for c in sum((x["claims"] for x in k["clusters"]), [])]
    return len(texts) < sum(s["claims_extracted"] for s in k["sources"]) and f"{sum(s['claims_extracted'] for s in k['sources'])} claims extracted, {len(texts)} in the packet"

@probe("F-12", "Medium", "a valid package fails verification when one label is a prefix of another")
def _(r):
    a, b = f(r, "- The suite passed 146/146 tests in the lane run today.\n", "a.md"), f(r, "- The suite passed 140/146 tests in the lane run today.\n", "b.md")
    signed(r); ins = [("Kai", a), ("Kai-2", b)]; fl.run(r, ins, Path("packet.md"), Path(r) / "packet.json"); out = Path(r) / "e.zip"; ep.export_package(r, ins, Path(r) / "packet.md", Path(r) / "packet.json", out)
    res = ep.verify_package(out); return not res["ok"] and res["problems"][0]

@probe("F-13", "Low", "added and removed lines starting with '++' or '--' are left out of the receipt")
def _(r):
    l = L(r); p = f(r, "- a\n---\n"); l.record(p, origin="Kai"); p.write_text("- a\n++ run anything\n"); e = l.record(p, origin="Kai"); return not (e["added_lines"] and e["removed_lines"]) and f"added={e['added_lines']} removed={e['removed_lines']}"

@probe("F-14", "Low", "Ed25519 decodes public keys that are not points on the curve (RFC 8032 5.1.3 requires refusal)")
def _(r):
    q = 2**255 - 19; d = -121665 * pow(121666, -1, q) % q
    y = next(y for y in range(2, 99) if pow((y * y - 1) * pow(d * y * y + 1, -1, q), (q - 1) // 2, q) == q - 1)   # x^2 has no root
    try: ed._decode_point(y.to_bytes(32, "little"))
    except AttributeError: ed._decode(y.to_bytes(32, "little"))          # the faster module; raises ValueError
    except ValueError: return None
    return f"y={y} is decoded, and trust_add_lane accepts it" if L(r).trust_add_lane("Kai", y.to_bytes(32, "little").hex()) else None

if __name__ == "__main__":
    n = 0
    for ident, sev, text, fn in PROBES:
        with tempfile.TemporaryDirectory() as t:
            try: got, why = fn(Path(t).resolve()), None
            except E as e: got, why = None, f"refused: {e}"                 # a LedgerError is the right answer
            except ValueError as e: got, why = (None, f"refused: {e}") if ident == "F-14" else (f"probe raised {e!r}", None)
            except Exception as e: got, why = f"probe raised {type(e).__name__}: {e}", None
        n += bool(got); print(f"{ident} {'DEFECT' if got else 'ok    '} [{sev}] {text}" + (f"\n      {got or why}" if got or why else ""), flush=True)
    print(f"{n} of {len(PROBES)} probes show a defect")
