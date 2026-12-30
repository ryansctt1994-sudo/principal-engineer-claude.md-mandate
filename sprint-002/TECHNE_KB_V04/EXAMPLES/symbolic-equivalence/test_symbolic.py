from unittest import TestCase
from symbolic_cases import algebra,numerical,conjecture
class Tests(TestCase):
    def test_cancel_domain(self):
        r=algebra()
        self.assertEqual(r["cancelled"],"x + 1")
        self.assertEqual(r["original_at_one"],"nan")
        self.assertEqual(r["reduced_at_one"],"2")
        self.assertEqual(r["fraction_checks"],64)
    def test_root_domain(self):
        self.assertEqual(algebra()["root_real"],"Abs(x)")
        self.assertEqual(algebra()["root_at_minus_two"],"2")
    def test_conjugate(self):
        self.assertTrue(algebra()["conjugate_identity"])
    def test_cancelled_float(self):
        r=numerical()
        self.assertEqual(sum(x["direct"]==0 for x in r),3)
        self.assertLess(max(x["stable_relative_error"] for x in r),1e-14)
    def test_exact_candidate(self):
        a=conjecture()
        self.assertTrue(a["base"])
        self.assertTrue(a["zero_difference_polynomial"])
        self.assertEqual(a["heldout_matches"],16)
