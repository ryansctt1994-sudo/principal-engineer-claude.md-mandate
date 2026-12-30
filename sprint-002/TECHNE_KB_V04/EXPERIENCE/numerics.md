# Pendulum integration and cost proxies
When to load: ODE solver selection, stiffness, physical checks.
Confidence: High scoped reproduction; no portable performance guarantee.
Last_verified: 2026-12-30 (source evidence reviewed for this consolidation; execution date in linked archive).
Disposition: retained as distilled knowledge; original records preserved.
Corrective: yes.

**Attempt:** Compare fixed RK4, custom adaptive RK4 and SciPy RK45 across 56 cases.

**Observed:** Fixed 1/56 in error tolerance; custom and RK45 56/56; RK45 227,272 vs 481,584 RHS calls; max scaled error 8.0462e-7 versus 2e-6 gate.

**Correction / action:** Prefer validated library solver for matching workloads; assess stiffness, sample energy monotonicity for damped and drift for undamped. Shared RHS/reference means symmetry is not independent proof. RHS calls are not wall time.

**Evidence:** Synthesis 004 archive, projects/pendulum and projects/decision-value/AUDIT_NOTES.md; see SOURCES.md.

**Related:** [Numerical synthesis](../SKILLS/numerical-synthesis/SKILL.md).
