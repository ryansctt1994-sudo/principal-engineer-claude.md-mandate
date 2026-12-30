"""Run FERRY v0.5's own, unmodified test files with a candidate swapped in.
Usage: python3 run_ferry_suite.py FERRY_DIR {original|files|sqlite} [--fast-ed25519] [test_module ...]"""
import os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); ferry, store, *rest = sys.argv[1:]
sys.path[:0] = [os.path.abspath(ferry), HERE + "/candidates"]; sys.dont_write_bytecode = True; os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
if "--fast-ed25519" in rest:
    rest.remove("--fast-ed25519"); import ed25519_fast; sys.modules["ed25519_pure"] = ed25519_fast
import provenance_ledger
if store == "files": from safe_files import SafeFileLedger as C
elif store == "sqlite": from sqlite_store import SqliteLedger as C
else: C = provenance_ledger.Ledger
provenance_ledger.Ledger = C
mods = rest or ["test_ferry_auditor", "test_provenance_ledger", "test_ferry_ledger", "test_trust", "test_v04", "test_v05"]
r = unittest.TextTestRunner(verbosity=0, stream=open(os.devnull, "w")).run(unittest.defaultTestLoader.loadTestsFromNames(mods))
bad = r.failures + r.errors
print(f"{store}: {r.testsRun} run, {len(bad)} not passing"); [print("  ", t.id(), "-", m.strip().splitlines()[-1][:110]) for t, m in bad]
