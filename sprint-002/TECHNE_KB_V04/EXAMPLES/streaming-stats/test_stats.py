"""Standalone example tests; original full experimental suite remains in evidence archive."""
from unittest import TestCase
from fractions import Fraction
from stats import Moments, collect, merged

class Tests(TestCase):
    def test_large_offset(self):
        xs=[1e16+x for x in (0,2,4,6,8)]
        z=[Fraction(x) for x in xs];mean=sum(z)/len(z)
        ref=sum((x-mean)**2 for x in z)/len(z)
        self.assertEqual(collect(xs).variance,float(ref))
    def test_merge(self):
        xs=list(range(-10,11))
        self.assertAlmostEqual(merged(xs,3).variance,collect(xs).variance)
    def test_empty(self):
        with self.assertRaises(ValueError): _=Moments().variance
    def test_overflow(self):
        m=collect([1e308])
        with self.assertRaises(OverflowError):m.add(-1e308)
    def test_nonfinite(self):
        with self.assertRaises(ValueError):collect([float("nan")])
