"""1,000 payments over a network that loses one message in five. A lost request and a lost reply look the
same to the client. What did the server do? Standard library. Run: python3 retry.py"""
import itertools, random

class Server:
    def __init__(self): self.applied, self.seen = [], {}
    def pay(self, payment, key=None):
        """The key and the effect must be stored together, in one transaction."""
        if key is not None:
            if key in self.seen:
                if self.seen[key] != payment: raise ValueError("same key, different request")
                return
            self.seen[key] = payment
        self.applied.append(payment)

def send(server, rng, payment, key, loss=.2):
    if rng.random() < loss: return False           # the request was lost
    server.pay(payment, key); return rng.random() >= loss      # done, but the reply may be lost

def run(attempts, key_for):
    """(payments never made, payments made twice or more)"""
    rng, server, fresh = random.Random(1), Server(), itertools.count()
    for p in range(1000):
        for _ in range(attempts):
            if send(server, rng, p, key_for(p, fresh)): break
    counts = [server.applied.count(p) for p in range(1000)]; return counts.count(0), sum(c > 1 for c in counts)

WAYS = {"no retry": (1, lambda p, n: None), "retry, no key": (20, lambda p, n: None), "retry, new key each time": (20, lambda p, n: next(n)), "retry, same key": (20, lambda p, n: p)}
if __name__ == "__main__":
    print(f"{'':26}{'never made':>11}{'made twice':>12}")
    for name, way in WAYS.items(): never, twice = run(*way); print(f"{name:26}{never:11}{twice:12}")
