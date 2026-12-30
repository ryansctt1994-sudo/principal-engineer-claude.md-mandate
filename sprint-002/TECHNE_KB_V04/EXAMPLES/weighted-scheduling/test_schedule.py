import unittest
from schedule import best_weight,exhaustive,earliest_finish_heuristic
class Tests(unittest.TestCase):
    def test_empty_and_negative(self):
        self.assertEqual(best_weight([]),0)
        self.assertEqual(best_weight([(0,1,-5)]),0)
    def test_boundary_and_overlap(self):
        self.assertEqual(best_weight([(0,1,2),(1,2,3),(0,2,4)]),5)
    def test_greedy_counterexample(self):
        jobs=[(0,2,1),(2,4,1),(0,4,5)]
        self.assertEqual(earliest_finish_heuristic(jobs),2)
        self.assertEqual(best_weight(jobs),exhaustive(jobs))
        self.assertEqual(best_weight(jobs),5)
    def test_duplicates(self):
        self.assertEqual(best_weight([(0,1,4),(0,1,4)]),4)
    def test_invalid(self):
        for jobs in [[(1,1,4)],[(2,1,4)],[(0,1,2.0)],[(0,1)]]:
            with self.subTest(jobs=jobs),self.assertRaises(ValueError):
                best_weight(jobs)
