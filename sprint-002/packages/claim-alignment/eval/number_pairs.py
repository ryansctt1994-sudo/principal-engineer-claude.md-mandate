"""Generated pairs of quantities, judged by a second, separate implementation in exact fractions.
Usage: number_pairs.py [--frozen]     --frozen checks version 0.1.0, the one used for the held-out result."""
import collections, math, os, random, sys
from fractions import Fraction
UNITS = (dict(ms="1/1000", s="1", min="60", h="3600"), dict(mm="1/1000", cm="1/100", m="1", km="1000")); LIMITS = ("", "", "at most ", "at least ")

def interval(limit, digits, factor):
    """What the writer said: a limit at its word, a figure to its last written digit."""
    v, k = Fraction(digits), Fraction(factor); half = Fraction(1, 2 * 10 ** len(digits.partition(".")[2]))
    return (0, v * k) if limit == "at most " else (v * k, math.inf) if limit else ((v - half) * k, (v + half) * k)
def expected(p, a, b):
    low, high = max(a[0], b[0]), min(a[1], b[1])
    if low > high or (low == high and not all(p)): return "contradictory"
    if any(p): return "equivalent" if all(p) and a == b else "compatible"
    x, y = sum(a) / 2, sum(b) / 2; return "equivalent" if abs(x - y) <= Fraction(1, 20) * max(x, y) else "compatible"
def pairs(n, seed):
    """(claim A, claim B, right label)"""
    r = random.Random(seed)
    while n:
        units = r.choice(UNITS); u, v = r.choice(list(units)), r.choice(list(units)); p = r.choice(LIMITS), r.choice(LIMITS)
        x = r.uniform(.2, r.choice((2, 20, 900))); a = f"{x:.{r.choice((0, 1, 2))}f}"; b = f"{float(Fraction(a) * Fraction(units[u]) / Fraction(units[v])) * r.choice((1, 1, 1.01, 1.1, .7, 3)):.{r.choice((0, 1, 2))}f}"
        if float(a) and float(b): n -= 1; yield f"The value is {p[0]}{a} {u} here.", f"The value is {p[1]}{b} {v} here.", expected(p, interval(p[0], a, units[u]), interval(p[1], b, units[v]))

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here + ("/frozen_0.1.0" if "--frozen" in sys.argv else "/.."))
    import claimalign
    wrong, seen, total = collections.Counter(), {}, 0
    for a, b, want in pairs(20000, int(os.environ.get("SEED", 1))):
        got = claimalign.align(a, b).label; total += 1
        if got != want: wrong[want, str(got)] += 1; seen.setdefault((want, str(got)), (a, b))
    print(f"claimalign {claimalign.__version__}: {sum(wrong.values())} of {total} generated pairs wrong ({100 * sum(wrong.values()) / total:.0f}%)")
    for k, c in wrong.most_common(): print(f"{c:6}  should be {k[0]:14} was {k[1]:16} {seen[k][0]}  /  {seen[k][1]}")
