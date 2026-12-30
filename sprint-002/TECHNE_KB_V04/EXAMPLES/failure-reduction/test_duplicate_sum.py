import unittest
from itertools import product
from duplicate_sum import reduce_failure,same_failure,broken_total
class Tests(unittest.TestCase):
    def test_reduced_failure(self):
        xs,_=reduce_failure([4,1,4,2,7,7,3])
        self.assertTrue(same_failure(xs))
        self.assertEqual(len(xs),2)
        self.assertTrue(all(not same_failure(xs[:i]+xs[i+1:]) for i in range(len(xs))))
    def test_rejects_nonfailure(self):
        for xs in ([],[1,2,3],[-1,-1]):
            with self.assertRaises(ValueError):reduce_failure(xs)
    def test_small_domain(self):
        tested=0
        for n in range(1,6):
            for xs in product((1,2,3), repeat=n):
                if same_failure(xs):
                    small,_=reduce_failure(xs)
                    self.assertEqual(len(small),2)
                    self.assertTrue(same_failure(small))
                    tested+=1
        self.assertEqual(tested,348)
    def test_correction(self):
        self.assertNotEqual(broken_total([7,7]),sum([7,7]))
        self.assertEqual(sum([7,7]),14)
