from unittest import TestCase
from queue_model import START,CAP,ring,spec,invariant,step,check,random_trials
class Tests(TestCase):
    def test_initial_and_empty(self):
        self.assertTrue(invariant(START,()))
        self.assertEqual(ring(START,"get"),(START,("empty",)))
    def test_fifo_and_full(self):
        s,q=START,()
        for a in ("put1","put0","put1","put0","get","get","get","get"):
            s,q,ok=step(s,q,a,False)
            self.assertTrue(ok)
        self.assertEqual(q,())
    def test_complete(self):
        r=check()
        self.assertTrue(r["pass_"])
        self.assertEqual(r["transitions"],r["states"]*3)
    def test_mutant_replay(self):
        r=check(True);self.assertFalse(r["pass_"])
        s,q=START,()
        for i,a in enumerate(r["counterexample"]):
            s,q,ok=step(s,q,a,True)
            self.assertEqual(ok,i<len(r["counterexample"])-1)
    def test_random_correct_control(self):
        self.assertEqual(random_trials(6,False)["failures"],0)
        self.assertEqual(random_trials(12,False)["failures"],0)
