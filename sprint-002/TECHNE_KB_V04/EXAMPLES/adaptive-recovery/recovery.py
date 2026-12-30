"""Small sequential polarity estimators for synthetic audited feedback."""
from collections import deque
from math import isfinite

class Fixed:
    state = 1
    def update(self, x):
        return self.state

class Cumulative:
    def __init__(self): self.state, self.total = 1, 0.0
    def update(self, x):
        self.total += x
        if self.total: self.state = 1 if self.total > 0 else -1
        return self.state

class Window:
    def __init__(self, width=8):
        self.state, self.values = 1, deque(maxlen=width)
    def update(self, x):
        self.values.append(x)
        total = sum(self.values)
        if total: self.state = 1 if total > 0 else -1
        return self.state

class EWMA:
    def __init__(self, alpha=.25):
        self.state, self.value, self.alpha = 1, 1.0, alpha
    def update(self, x):
        self.value += self.alpha * (x-self.value)
        if self.value: self.state = 1 if self.value > 0 else -1
        return self.state

class Sequential:
    """One-sided opposing evidence relative to current state, reset on switch.
    Heuristic CUSUM-style detector: not a calibrated likelihood-ratio test.
    """
    def __init__(self, threshold=4., clip=None):
        self.state, self.evidence = 1, 0.
        self.threshold, self.clip = threshold, clip
    def update(self, x):
        if not isfinite(x): raise ValueError("finite audit required")
        if self.clip is not None: x=max(-self.clip,min(self.clip,x))
        self.evidence=max(0.,self.evidence-self.state*x)
        if self.evidence>=self.threshold:
            self.state=-self.state
            self.evidence=0.
        return self.state

def estimators():
    return {
        "fixed":Fixed(), "cumulative":Cumulative(), "window8":Window(),
        "ewma25":EWMA(), "sequential":Sequential(),
        "clipped_sequential":Sequential(clip=2.)
    }
