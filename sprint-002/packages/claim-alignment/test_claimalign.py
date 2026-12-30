"""python3 -m unittest   (standard library only; sentences here are not from the evaluation data)"""
import math, os, sys, time, unittest
from claimalign import Claim, align, quantities
from claimalign.quantity import compare
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "eval")); from number_pairs import pairs
q = lambda t: quantities(t)
rel = lambda a, b: compare(q(a), q(b))[0]

class Quantities(unittest.TestCase):
    def test_units_convert(self):
        for a, b in (("It took 90 s", "It took 1.5 minutes"), ("a 2 kg mass", "a 2000 g mass"), ("0.4 MB of data", "400 kB of data"), ("moves at 36 km/h", "moves at 10 m/s"), ("5 mL per minute", "5 cm3/min")): self.assertEqual(rel(a, b), "agree", (a, b))
    def test_values_conflict(self):
        for a, b in (("It took 90 s", "It took 90 ms"), ("weighs 3.1 kg", "weighs 3.4 kg"), ("in 7 steps", "in 8 steps"), ("10/12 tests", "11/12 tests"), ("70% of users", "one in 20 % of users")): self.assertEqual(rel(a, b), "conflict", (a, b))
    def test_rounding_and_about(self):
        self.assertEqual(rel("3.14 m", "3.1 m"), "agree"); self.assertEqual(rel("about 100 m", "104 m"), "agree"); self.assertEqual(rel("100 m", "104 m"), "conflict")
    def test_limits_and_ranges(self):
        for a, b, want in (("under 5 ms", "4 ms", "within"), ("under 5 ms", "6 ms", "conflict"), ("at least 5 nodes", "9 nodes", "within"), ("no more than 5 nodes", "9 nodes", "conflict"), ("never needs more than 5 nodes", "9 nodes", "conflict"), ("between 2 and 6 nodes", "4 nodes", "within"), ("2-6 nodes", "7 nodes", "conflict")): self.assertEqual(rel(a, b), want, (a, b))
        self.assertEqual(q("more than 3 s")[0].high, math.inf)
    def test_ratios_and_words(self):
        for a, b in (("3 of 4 nodes", "75% of the nodes"), ("9/9 checks", "all checks"), ("zero errors", "no errors"), ("two million rows", "2,000,000 rows")): self.assertEqual(rel(a, b), "agree", (a, b))
    def test_different_things_are_not_compared(self):
        for a, b in (("4 nodes", "9 disks"), ("4 s", "9 m"), ("30 of the nodes", "90 nodes"), ("in 2019", "in 2020"), ("version 1.2", "version 1.3")): self.assertEqual(rel(a, b), "none", (a, b))
    def test_numbers_without_a_usable_value(self):
        for a, b in (("It took " + "9" * 400 + " s", "It took 5 s"), ("5 s", "5." + "1" * 400 + "9" * 9 + " s"), ("0/0 tests", "1/0 tests"), ("0 of 0 tests", "5 of 9 tests")): self.assertIn(rel(a, b), ("none", "agree"), (a, b))
        self.assertEqual((q("9" * 400 + " s"), q("0 of 0 tests")), ([], []))
    def test_from_to_uses_the_result(self): self.assertEqual(rel("fell from 9 to 4 ms", "is 4 ms"), "agree"); self.assertEqual(rel("fell from 9 ms to 4 ms", "fell from 9 to 4 ms"), "agree"); self.assertEqual(rel("5 nodes and 9 disks", "5 nodes"), "agree")

class Fields(unittest.TestCase):
    def test_parse(self):
        c = Claim.parse("As of v2.1 the node may restart in 3 s on ARM boards if the log is empty (see run.log)", source="lane A")
        self.assertEqual((c.temporal, c.stage, c.hedged, c.source), (("2.1",), "new", True, "lane A")); self.assertTrue(c.conditions[0].startswith("if the log")); self.assertIn("run.log", c.evidence); self.assertEqual(c.quantities[0].dim, "time"); self.assertTrue(any(p == "on" for p, _ in c.scope))
    def test_a_setting_explains_a_difference_only_between_matching_claims(self):
        no = lambda p, h: {"contradiction": .95, "neutral": .04, "entailment": .01}
        self.assertEqual(align("The cache hit rate rose on arm", "The cache hit rate fell on x86", no).label, "different_scope")
        a = "In a cohort of older adults the screening programme reduced falls and fractures over several years of careful follow-up"
        b = "Screening increased falls in hospital wards with high staff turnover"
        self.assertEqual(align(a, b, no, lambda x, y: .8).label, "contradictory"); self.assertIn(align(a, b).label, (None, "insufficient"))
    def test_no_more_than_is_not_a_revision(self): self.assertEqual((Claim.parse("The lift carries no more than 9 people").stage, Claim.parse("The lift is no more").stage), ("", "new"))
    def test_empty_and_odd_input(self):
        for t in ("", " ", "?", "7", "\u2028", "a" * 5000, "((((", "5 5 5 5 / / /"): self.assertIsNotNone(align(t, "The node restarts.")); align(t, t)

    def test_input_that_is_not_one_claim(self):
        for bad in (None, 5, b"x", ["a"]):
            with self.assertRaisesRegex(TypeError, type(bad).__name__): align(bad, "The node restarts.")
        for a, b in (("The node restarts. " * 60, "The node restarts."), ("The node restarts.", "The node restarts. " * 60)): v = align(a, b); self.assertIsNone(v.label); self.assertIn("1140 characters", v.reasons[0])
        with self.assertRaises(ValueError): Claim.parse("a " * 600)
        self.assertIsNotNone(Claim.parse("a " * 500))
    def test_hostile_input_stays_fast(self):
        t = time.perf_counter()
        for x in ("5 s ", "1,", "in x ", "in 5 s ", "if ", "a.", "a/", "(", " ", "a", "9", "no a ", "all a ", "at least 5 ", "v1.", "5 to ", "if\n", "a, "): align((x * 1000)[:1000], ("b " + x * 1000)[:1000])
        self.assertLess(time.perf_counter() - t, 20)

class Rules(unittest.TestCase):
    def check(self, want, a, b, **k):
        for x, y in ((a, b), (b, a)): v = align(x, y, **k); self.assertEqual(v.label, want, (x, y, v)); self.assertTrue(v.reasons)
    def test_each_label(self):
        self.check("equivalent", "The restart takes 2 minutes.", "The restart takes 120 s."); self.check("contradictory", "The restart takes 2 minutes.", "The restart takes 9 minutes.")
        self.check("contradictory", "The node accepts late votes.", "The node rejects late votes."); self.check("compatible", "The restart takes under 2 minutes.", "The restart takes 70 s."); self.check("different_scope", "The restart takes 2 s in summer.", "The restart takes 9 s in winter.")
        self.check("conditional", "The restart takes 2 s.", "The restart takes 2 s unless the log is damaged."); self.check("revised", "The restart originally took 9 s.", "The restart takes 2 s."); self.check("insufficient", "The restart takes 2 s.", "Lunch is served at noon.")
    def test_rules_alone_abstain_when_wording_does_not_decide(self): self.assertTrue(align("The node keeps votes in memory.", "The node writes votes to a log.").abstained)

class Models(unittest.TestCase):
    P = staticmethod(lambda c=0., n=0., e=0.: lambda p, h: {"contradiction": c, "neutral": n, "entailment": e})
    def test_numbers_outrank_the_model_on_units(self): self.assertEqual(align("The restart takes 2 minutes.", "The restart takes 120 s.", nli=self.P(c=.95)).label, "equivalent")
    def test_model_decides_what_wording_cannot(self):
        a, b = "The node keeps votes in memory.", "The node never holds votes in memory at all, only on disk."
        self.assertEqual(align(a, b, nli=self.P(c=.99)).label, "contradictory"); self.assertEqual(align(a, b, nli=self.P(e=.99)).label, "equivalent"); self.assertEqual(align(a, b, nli=self.P(n=1.)).label, "compatible")
    def test_unsure_model_abstains(self): self.assertTrue(align("The node keeps votes in memory.", "The node holds votes in RAM memory.", nli=self.P(c=.6, n=.4)).abstained)
    def test_scope_is_not_reported_as_contradiction(self): self.assertEqual(align("The restart takes 2 s in summer.", "The restart takes 9 s in winter.", nli=self.P(c=.99)).label, "different_scope")

    def test_the_nli_backend_refuses_a_pair_it_cannot_read_whole(self):
        try: from claimalign.backends.roberta_numpy import RobertaNLI
        except ImportError: self.skipTest("needs numpy")
        class Tokens:
            def encode(self, t): self.ids = t.split(); return self
        m = object.__new__(RobertaNLI); m.tok, m.w, m.max_len = Tokens(), {}, 512
        with self.assertRaisesRegex(ValueError, "604 tokens; this model reads 512"): m.probabilities("a " * 400, "b " * 200)

class AgainstExactArithmetic(unittest.TestCase):
    """Up to 0.2.0 one generated pair in four was wrong, and no hand-written pair showed it."""
    def test_generated_pairs(self):
        seen = set()
        for a, b, want in pairs(3000, 7): self.assertEqual(align(a, b).label, want, (a, b)); seen.add(want)
        self.assertEqual(seen, {"equivalent", "compatible", "contradictory"})
    def test_two_limits(self):
        for a, b in (("The free plan allows up to 5 projects.", "The free plan allows up to 8 projects."), ("The tank can hold up to 40 l.", "The tank holds no more than 25 l."), ("Passwords must have at least 8 characters.", "Passwords need at least 12 characters.")): self.assertEqual(align(a, b).label, "contradictory", (a, b))
        for a, b in (("The run took at most 9 s.", "The run took at most 4 s."), ("Latency stayed below 300 ms.", "Latency stayed below 500 ms."), ("The tank can hold up to 40 l.", "The tank holds 25 l now, up to 40 l.")): self.assertNotEqual(align(a, b).label, "contradictory", (a, b))
    def test_found_this_way(self):
        for a, b, want in (("Accuracy was 0.91.", "Accuracy was 0.92.", "contradictory"), ("Accuracy was 91%.", "Accuracy was 91.3%.", "equivalent"), ("The run takes no more than 9 s.", "The run takes no more than 4 s.", "compatible"), ("The run takes 3 s.", "The run takes 3.4 s.", "compatible"),
                           ("The road is at least 3 km long.", "The road is at most 2 km long.", "contradictory"), ("The gap is 1931 mm wide.", "The gap is 1950 mm wide.", "contradictory"), ("100% of the tests passed.", "99.7% of the tests passed.", "contradictory")): self.assertEqual(align(a, b).label, want, (a, b))
if __name__ == "__main__": unittest.main()
