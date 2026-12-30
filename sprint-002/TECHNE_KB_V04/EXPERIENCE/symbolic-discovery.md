# Symbolic domain holes, stability and textbook rediscovery
When to load: algebraic transformations, numerical cancellation, conjecture checking.
Standing: locally exercised; known mathematical results.
Confidence: high for exact identities under stated domains and local numerical evaluation; no new mathematical novelty or general stability guarantee.
Last_verified: 2026-12-30.
Disposition: retain domain and floating-point counterexamples, and an exact discovery-to-proof pattern.
Corrective: yes.

SymPy 1.14.0: cancel((x²−1)/(x−1)) gives x+1; 64 random exact rational checks passed away from x=1. At x=1, original is undefined (SymPy nan), reduced expression gives 2. Real sqrt(x²) gives Abs(x); at x=−2 gives 2, not −2.

For sqrt(x+1)−sqrt(x), conjugate identity simplifies exactly. Numerical evaluation of nine scales including 0 through 10³⁰: direct formula returned zero on the three largest inputs, despite positive exact real result. Rationalized formula's largest relative difference from a 110-digit Decimal reference was 1.3173e−16. Reference uses exact received binary64 inputs; not an arbitrary-precision proof for all x.

Rediscovered known sum-of-cubes formula: interpolate five exact samples under a degree≤4 hypothesis; candidate n²(n+1)²/4; 16/16 fresh sample points n=5..20 agree. Then independently check the base P(0)=0 and exact polynomial identity P(n)−P(n−1)=n³. These two conditions imply the identity for all nonnegative integers by induction. Fitting and samples alone do not. This is a teaching example of using a known mathematical representation, not novel discovery or evidence that an LLM learns by memory.

Evidence: [design](../EXAMPLES/symbolic-equivalence/DESIGN.md), [results](../EXAMPLES/symbolic-equivalence/results.json), [five unit tests](../EXAMPLES/symbolic-equivalence/tests.txt).
Related: [Symbolic equivalence](../KNOWLEDGE/symbolic-equivalence.md), [Mathematical discovery](../KNOWLEDGE/mathematical-discovery.md).
