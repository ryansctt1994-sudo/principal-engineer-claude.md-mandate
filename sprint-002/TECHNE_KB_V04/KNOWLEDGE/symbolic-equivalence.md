# Symbolic equivalence, domains and numerical evaluation
When to load: simplifying expressions, rewriting formulas, verifying identities, using SymPy, cancellation or floating-point error.
Standing: established reasoning; locally exercised with SymPy 1.14.0 and exact/high-precision references.

Distinguish structural equality (same expression representation), mathematical equality on a stated domain, and numerical agreement within a tolerance. SymPy's == is structural, Eq represents an equation, and transformations such as expand/cancel can help show equality for suitable classes. General simplify is heuristic: nonzero or unchanged output does not by itself disprove equality. Conversely, a simplification does not authorize forgetting branch conditions, excluded denominators, parameter assumptions, or singularities.

Example: (x²−1)/(x−1) simplifies to x+1 as a rational function but the original expression excludes x=1. On the real line sqrt(x²)=|x|, not x unless x≥0. Use explicit assumptions, exact rational inputs, and independently evaluated samples; sample agreement is not a proof for unbounded domains. For polynomial equalities, a coefficient-wise exact zero test on the difference is a stronger method.

Equivalent formulas may have different floating-point behavior. For x≥0, sqrt(x+1)−sqrt(x) = 1/(sqrt(x+1)+sqrt(x)); direct subtraction can lose nearly all significance as x grows. Compare both against high-precision evaluation on the received input, not against the same inaccurate formula. A stable alternative for tested finite values is not a blanket guarantee against overflow or rounding.

Sources: [SymPy equality gotchas](https://docs.sympy.org/latest/explanation/gotchas.html), [simplification](https://docs.sympy.org/latest/tutorial/simplification.html), [assumptions](https://docs.sympy.org/latest/guides/assumptions.html).
Related: [Numerical stability](numerical-stability.md), [worked symbolic example](../EXPERIENCE/symbolic-discovery.md), [symbolic verification skill](../SKILLS/symbolic-verification/SKILL.md).
