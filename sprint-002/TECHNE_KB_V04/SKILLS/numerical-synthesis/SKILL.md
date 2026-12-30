---
name: numerical-synthesis
description: "Combine numerical stability analysis, differential comparison and generated invariants when building or adapting scientific solvers."
metadata:
  author: SYMMIND-TECHNE
  version: '0.1.0'
  status: working-local-recipe
---
# Numerical synthesis
1. Build the smallest useful numerical baseline; write the domain and measurable error target.
2. Compare against a separately implemented solver at tighter tolerance, and check physical invariants (symmetry, equilibrium, conserved or dissipated energy) independent of solver implementation.
3. Generate ordinary and difficult parameter families with fixed seeds. Save outliers, not just averages.
4. If the simple method fails, change the method or adapt step size. If the solution works but is expensive, try a mature existing library before introducing more custom complexity.
5. Keep the implementation that best satisfies this workload's error and resource goals; count computation separately from timing.
6. Record what worked, broke, and should change in LOG.md. This recipe is available on demand for experimental use; it is not independently qualified.

Worked example in Synthesis 004 evidence archive: projects/pendulum, nonlinear damped pendulum. The comparison used SciPy DOP853 as a high-accuracy numerical reference, not an exact proof; the compared solvers share the dynamics function. Do not infer general stability or performance from one example.

## Use and finish
- Activation: ODE or simulation with a numerical reference and checkable physical invariants.
- Failure / recovery: If solver diverges or step budget exhausts, diagnose scaling/stiffness and compare appropriate solver; if no independent reference, limit claim.
- Termination: Correctness bounds evaluated, resource metrics and failed controls recorded; otherwise explicitly unresolved.
- Evidence: [numerical-synthesis ](../../EXPERIENCE/numerics.md). See SOURCES.md for original archive and project paths.
