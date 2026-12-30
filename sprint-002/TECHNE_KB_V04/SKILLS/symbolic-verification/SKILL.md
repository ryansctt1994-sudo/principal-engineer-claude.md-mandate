---
name: symbolic-verification
description: "Verify symbolic formulas and mathematical conjectures using exact algebra, explicit domains, counterexamples and independent numerical checks."
metadata:
  status: locally-exercised-example
  evidence: exact polynomial identities and numerical cancellation
---
# Symbolic verification
Activation: a proposed mathematical identity, rewrite or closed form.
1. Specify domain, variables, branch choices, singular points and representation.
2. Use exact arithmetic and a suitable transformation or normal form. Inspect denominator zeros and assumptions; do not assume general simplify is a complete decision procedure.
3. Check exact sample points with independent calculations and deliberately test domain boundaries.
4. For general claims derive a proof (e.g. coefficient equality or induction) instead of inferring truth from random agreement. If only sample evidence exists, label it.
5. For numerical use, compare candidate formulas against a high-precision reference and resource constraints on appropriate scales.
Failure: structurally different expressions can be equal; algebraic cancellation can erase domain holes; equal expressions can evaluate with divergent floating-point error.
Termination: scoped equivalence or counterexample, domain restrictions, and numerical limitations.
References: [Symbolic equivalence](../../KNOWLEDGE/symbolic-equivalence.md), [Discovery](../../KNOWLEDGE/mathematical-discovery.md), [Experience](../../EXPERIENCE/symbolic-discovery.md).
