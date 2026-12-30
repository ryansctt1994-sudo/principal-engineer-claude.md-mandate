from unittest import TestCase
from retrieval import tokens,grams,cosine,ordered,fuse,score_rank,gate,run
class Tests(TestCase):
    def test_token_and_cosine(self):
        self.assertEqual(tokens("A graph GRAPH"),["graph","graph"])
        g=grams("graph search");self.assertAlmostEqual(cosine(g,g),1)
        self.assertEqual(cosine(g,grams("")),0)
    def test_fusion(self):
        self.assertEqual(fuse(["a","b"],["b","c"])[0],"b")
        self.assertEqual(ordered({"z":2,"a":2,"b":0}),["a","z"])
    def test_metrics(self):
        self.assertEqual(score_rank(["a","b"],["x","a"]),{"recall":.5,"rr":.5,"hit":1})
        with self.assertRaises(ValueError):score_rank([],[])
    def test_gate(self):
        self.assertTrue(gate("graph search",["a"],{"a":"graph search"}))
        self.assertFalse(gate("graph search",["a"],{"a":"graph"}))
    def test_corpus(self):
        r=run()
        self.assertEqual(r["cards"],41)
        self.assertEqual(len(r["rows"]),52)
        self.assertEqual(r["summary"]["lexical"]["controls"],6)
