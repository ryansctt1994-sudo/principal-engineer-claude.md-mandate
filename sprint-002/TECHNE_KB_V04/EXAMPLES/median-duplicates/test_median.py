import unittest
from fractions import Fraction
from median_demo import median, buggy, catalogue

class MedianTests(unittest.TestCase):
    def test_minimal_duplicate_failure(self):
        self.assertEqual(buggy([0,0,1]), Fraction(1,2))
        self.assertEqual(median([0,0,1]), 0)
        self.assertEqual([r[2] for r in catalogue()[:2]], [0,0])
    def test_even_exact(self):
        self.assertEqual(median([0, 1]), Fraction(1,2))
        self.assertEqual(median([10**100,10**100+1]), Fraction(2*10**100+1,2))
    def test_empty(self):
        with self.assertRaises(ValueError):
            median([])
    def test_finite_catalogue(self):
        rows = catalogue()
        self.assertEqual(sum(r[1] for r in rows), 363)
        self.assertEqual(sum(r[3] for r in rows), 0)
        self.assertGreater(sum(r[2] for r in rows), 0)
    def test_permutation_and_input_unchanged(self):
        xs = [9, -3, -3, 2]
        before = xs[:]
        self.assertEqual(median(xs), Fraction(-1,2))
        self.assertEqual(median(reversed(xs)), median(xs))
        self.assertEqual(xs, before)

if __name__ == "__main__":
    unittest.main()
