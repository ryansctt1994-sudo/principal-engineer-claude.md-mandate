import json, unittest
import score
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.r = score.run()
    def test_lexical_baseline_is_the_pilots(self):
        old = json.loads((score.PILOT / "results.json").read_text())["summary"]["lexical"]; new = self.r["summary"]["original | lexical"]
        self.assertAlmostEqual(new["recall@5"], old["recall"]); self.assertAlmostEqual(new["MRR@5"], old["rr"])
    def test_stored_results_are_reproduced(self): self.assertEqual(json.loads((score.HERE / "results.json").read_text()), json.loads(json.dumps(self.r)))
    def test_plain_queries_keep_the_relevance_sets(self):
        q = {x["id"]: x for x in score.queries()}
        for i in range(1, 21): self.assertEqual(q[f"P{i:02}"]["relevant"], q[f"R{i:02}"]["relevant"])
    def test_separation(self): self.assertEqual((score.separation([2, 3], [1]), score.separation([1], [1]), score.separation([0], [1])), (1, .5, 0))
    def test_interval_of_no_difference(self): self.assertEqual(score.interval([0] * 20), (0, 0))
if __name__ == "__main__": unittest.main()
