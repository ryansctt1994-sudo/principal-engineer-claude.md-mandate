import unittest
from lost_update import begin, begin_immediate, compare_and_set, no_transaction, run
class Tests(unittest.TestCase):
    def test_no_transaction_loses_one_silently(self): self.assertEqual(run(no_transaction), (1, []))
    def test_begin_refuses_the_stale_writer(self): n, told = run(begin); self.assertEqual((n, len(told)), (2, 1))
    def test_begin_immediate_makes_b_wait(self): n, told = run(begin_immediate); self.assertEqual(n, 2); self.assertTrue(told)
    def test_compare_and_set_needs_no_lock(self): self.assertEqual(run(compare_and_set), (2, []))
if __name__ == "__main__": unittest.main()
