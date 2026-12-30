"""Rules only: no model, no download, no dependency. Run: python3 examples/quickstart.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from claimalign import Claim, align

PAIRS = [
    ("The median commit takes 1.5 ms.", "The median commit takes 1500 microseconds.", "equivalent"),
    ("The service handles 200 requests per second.", "The service handles 900 requests per second.", "contradictory"),
    ("Commits take 1 ms on NVMe drives.", "Commits take 9 ms on spinning disks.", "different_scope"),
    ("The write survives a power cut.", "The write survives a power cut if the directory is synced.", "conditional"),
    ("The limit is 100 entries.", "The limit is now 500 entries.", "revised"),
    ("The queue holds at most 100 jobs.", "The queue holds 40 jobs.", "compatible"),
    ("The parser is written in Rust.", "Rainfall was low in March.", "insufficient"),
    ("The cache improves throughput on large files.", "Large files are served from the cache.", None),          # None: the wording does not settle it
]
if __name__ == "__main__":
    for a, b, expected in PAIRS:
        v = align(a, b); print(f"{str(v.label):16}{a}\n{'':16}{b}\n{'':16}because: {'; '.join(v.reasons)}\n")
        assert v.label == expected, (expected, v)
    c = Claim.parse("After version 2.1, the cache reduced p99 latency by 30 to 40 ms on arm64 if prefetch is enabled.")
    print("Fields of one claim:"); [print(f"  {k:12}{v}") for k, v in vars(c).items() if v]
