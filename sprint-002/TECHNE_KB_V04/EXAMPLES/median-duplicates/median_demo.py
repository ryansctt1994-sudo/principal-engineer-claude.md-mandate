"""Exact median of a nonempty finite sequence of integers."""
from fractions import Fraction
from itertools import product
from statistics import median as reference

def middle(ys):
    if not ys:
        raise ValueError("median requires at least one item")
    m = len(ys) // 2
    return Fraction(ys[m]) if len(ys) % 2 else Fraction(ys[m-1] + ys[m], 2)

def buggy(xs):
    return middle(sorted(set(xs)))

def median(xs):
    return middle(sorted(xs))

def catalogue():
    counts = []
    for n in range(1, 6):
        cases = list(product(range(3), repeat=n))
        # Reference float halves are exact for this small integer domain only.
        mismatches = sum(buggy(xs) != Fraction(reference(xs)) for xs in cases)
        corrected = sum(median(xs) != Fraction(reference(xs)) for xs in cases)
        counts.append((n, len(cases), mismatches, corrected))
    return counts

if __name__ == "__main__":
    print("length cases buggy_mismatches corrected_mismatches")
    for row in catalogue():
        print(*row)
    print("witness", [0, 0, 1], "buggy", buggy([0,0,1]), "correct", median([0,0,1]))
