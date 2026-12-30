import unittest
from quantity import compare, read
class Tests(unittest.TestCase):
    def test_units_and_precision(self): self.assertEqual([compare("1.2 m", "1200 mm"), compare("1.2 m", "1230 mm"), compare("1.20 m", "1230 mm"), compare("90 s", "1.5 min")], ["agree", "agree", "conflict", "agree"])
    def test_neighbours_differ(self): self.assertEqual([compare("1.2 s", "1.3 s"), compare("2 km", "3 km"), compare("0.1 s", "0.2 s"), compare("2 km", "2 km")], ["conflict", "conflict", "conflict", "agree"])
    def test_limits(self): self.assertEqual([compare("at most 100 ms", "0.04 s"), compare("0.04 s", "at most 100 ms"), compare("at most 100 ms", "2 s"), compare("at least 3 km", "2 km"), compare("at least 3 km", "at most 2 km"), compare("at most 9 s", "at most 4 s"), compare("at most 9 s", "at most 9.0 s"), compare("at most 2 s", "at least 2 s"), compare("at most 0.9 s", "0.91 s")],
                                               ["within", "within", "conflict", "conflict", "conflict", "within", "agree", "within", "conflict"])
    def test_other_dimensions_are_not_a_conflict(self): self.assertEqual(compare("5 ms", "5 %"), "not comparable")
    def test_symmetric(self):
        q = ["1.2 m", "1200 mm", "at most 2 m", "at least 1 m", "3 km", "at least 5 km"]
        for a in q:
            for b in q: self.assertEqual(compare(a, b), compare(b, a), (a, b))
    def test_refuses_what_it_cannot_read(self):
        for bad in ("fast", "3 parsecs", "-2 m", ""):
            with self.assertRaises(ValueError): read(bad)
if __name__ == "__main__": unittest.main()
