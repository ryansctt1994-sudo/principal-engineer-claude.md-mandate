# Mathematical discovery: from examples to proof
When to load: conjectures, sequences, symbolic relations, searching for invariants or closed forms.
Standing: established reasoning method; locally exercised on a known identity, not a new discovery.

1. Specify structure and domain; collect exact examples where possible.
2. Choose an explicit hypothesis class: polynomial degree, recurrence order, symmetry, or sparse basis. Fit/evaluate candidates; different representations affect what becomes easy to see.
3. Check fresh examples, extremal points and negative controls. Distinguish evidence of fit from proof.
4. Seek a proof appropriate to the family: polynomial coefficient identity, induction, invariant preservation, exact finite enumeration or proof assistant.
5. Record assumptions and the justified statement. If novelty matters, check established literature separately.

Illustration: assume the partial sum of cubes is a degree≤4 polynomial in n, interpolate five exact values, compare held-out values, then verify P(0)=0 and P(n)−P(n−1)=n³ as exact polynomial identity. This proves the known identity over nonnegative integers by induction, unlike interpolation alone. Other hypothesis classes could agree on every finite observation yet disagree later.

Related: [Symbolic equivalence](symbolic-equivalence.md), [discovery example](../EXPERIENCE/symbolic-discovery.md), [concept reuse](../FRONTIER/concept-reuse.md).
