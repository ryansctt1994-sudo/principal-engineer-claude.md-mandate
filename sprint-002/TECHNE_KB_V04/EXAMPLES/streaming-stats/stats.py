"""Mergeable population statistics for finite floating-point observations.
Designed for bounded finite magnitudes and representable intermediate sums.
"""
from dataclasses import dataclass
import math

@dataclass
class Moments:
    n: int=0
    origin: float=0.
    center: float=0.
    m2: float=0.

    def add(self, x):
        x=float(x)
        if not math.isfinite(x):raise ValueError("finite values only")
        if self.n==0:
            self.n=1;self.origin=x;return self
        y=x-self.origin
        count=self.n+1
        delta=y-self.center
        center=self.center+delta/count
        m2=self.m2+delta*(y-center)
        if not math.isfinite(center) or not math.isfinite(m2):raise OverflowError("intermediate overflow")
        self.n=count;self.center=center;self.m2=m2
        return self

    def merge(self, other):
        if not other.n:return self
        if not self.n:
            self.n=other.n;self.origin=other.origin;self.center=other.center;self.m2=other.m2
            return self
        count=self.n+other.n
        delta=(other.origin-self.origin)+(other.center-self.center)
        center=self.center+delta*(other.n/count)
        m2=self.m2+other.m2+delta*delta*(self.n/count)*other.n
        if not math.isfinite(center) or not math.isfinite(m2):raise OverflowError("intermediate overflow")
        self.n=count;self.center=center;self.m2=m2
        return self

    @property
    def mean(self):
        if not self.n:raise ValueError("empty")
        return self.origin+self.center

    @property
    def variance(self):
        if not self.n:raise ValueError("empty")
        return self.m2/self.n

def collect(xs):
    result=Moments()
    for x in xs:result.add(x)
    return result

def unshifted(xs):
    mean=m2=0.
    for n,x in enumerate(xs,1):
        d=x-mean;mean+=d/n;m2+=d*(x-mean)
    return m2/n

def naive(xs):
    return sum(x*x for x in xs)/len(xs)-(sum(xs)/len(xs))**2

def merged(xs,width):
    if width<=0:raise ValueError("positive chunk size")
    a=Moments()
    for i in range(0,len(xs),width):a.merge(collect(xs[i:i+width]))
    return a
