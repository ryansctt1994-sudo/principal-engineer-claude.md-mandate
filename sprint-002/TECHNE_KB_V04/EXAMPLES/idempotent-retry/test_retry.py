import unittest
from retry import WAYS, Server, run
class Tests(unittest.TestCase):
    def test_only_a_stable_key_gives_each_payment_once(self):
        r = {name: run(*way) for name, way in WAYS.items()}
        self.assertGreater(r["no retry"][0], 0); self.assertEqual(r["no retry"][1], 0)
        for bad in ("retry, no key", "retry, new key each time"): self.assertEqual(r[bad][0], 0); self.assertGreater(r[bad][1], 0)
        self.assertEqual(r["retry, same key"], (0, 0))
    def test_a_reused_key_with_another_request_is_refused(self):
        s = Server(); s.pay(1, "k"); s.pay(1, "k"); self.assertEqual(s.applied, [1])
        with self.assertRaises(ValueError): s.pay(2, "k")
if __name__ == "__main__": unittest.main()
