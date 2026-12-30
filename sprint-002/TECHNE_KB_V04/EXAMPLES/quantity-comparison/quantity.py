"""Compare two written quantities as intervals with units. Standard library. Run: python3 quantity.py
"1.2 m" means 1.15 to 1.25 m, because that is all the writer said. "at most 2 m" is taken at its word.
Exact fractions, so no floating-point surprises at the edges."""
import re
from fractions import Fraction
UNITS = {"us": ("s", "1/1000000"), "ms": ("s", "1/1000"), "s": ("s", "1"), "min": ("s", "60"), "h": ("s", "3600"), "mm": ("m", "1/1000"), "cm": ("m", "1/100"), "m": ("m", "1"), "km": ("m", "1000"), "%": ("%", "1")}

def read(text):
    """(dimension, low, high, is it a limit)"""
    m = re.fullmatch(r"\s*(at most|at least)?\s*(\d+(?:\.\d+)?)\s*(\S+)\s*", text)
    if not m or m[3] not in UNITS: raise ValueError(f"cannot read {text!r}")
    dim, factor = UNITS[m[3]]; value, half = Fraction(m[2]) * Fraction(factor), Fraction(1, 2 * 10 ** len(m[2].partition(".")[2])) * Fraction(factor)
    if m[1]: return (dim, 0, value, True) if m[1] == "at most" else (dim, value, float("inf"), True)
    return dim, value - half, value + half, False

def compare(a, b):
    """'agree', 'conflict', 'within' (a limit that allows the other) or 'not comparable'."""
    (da, la, ha, ka), (db, lb, hb, kb) = read(a), read(b)
    if da != db: return "not comparable"
    low, high = max(la, lb), min(ha, hb)
    if low > high or (low == high and not (ka and kb)): return "conflict"      # 1.2 and 1.3 share only the edge 1.25
    return "agree" if (la, ha) == (lb, hb) or not (ka or kb) else "within"

if __name__ == "__main__":
    for a, b in (("1.2 m", "1200 mm"), ("1.20 m", "1230 mm"), ("1.2 m", "1.3 m"), ("9 ms", "4 ms"), ("at most 100 ms", "0.04 s"), ("at most 100 ms", "2 s"), ("at most 9 s", "at most 4 s"), ("5 ms", "5 %")): print(f"{a:16}{b:13}{compare(a, b)}")
