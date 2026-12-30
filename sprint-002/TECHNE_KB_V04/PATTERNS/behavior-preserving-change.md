# Small coherent behavior-preserving changes
When to load: refactoring, maintenance, replacing code or dependency, code review.
Standing: source-supported engineering practice; not a universal size rule.

Choose the smallest coherent change that achieves the goal without unrelated edits. State intended behavior difference (or none). Define observable behavior, capture baseline, isolate change, compare old/new on a shared suite with exact or appropriately tolerant oracle. Inspect public interfaces and mutation effects, not just returned values. Use tests for failure behavior, empty and typical cases; preserve known intentional deviations.

A refactor is behavior-preserving for the stated contract, not proof that every unspecified property remains identical. A bug fix intentionally changes specified behavior: require a regression that fails on old and passes on new, alongside unchanged-behavior checks. If old behavior is itself wrong, do not use it as the sole oracle for new behavior.

Review design, clarity, functionality, tests and resource implications. Split work when separate changes are independently useful and testable; don't fragment a logically atomic state transition simply to make a short diff.

Sources: [Google small changes](https://google.github.io/eng-practices/review/developer/small-cls.html), [Google code review standard](https://google.github.io/eng-practices/review/reviewer/standard.html), [MIT abstraction functions](https://web.mit.edu/6.102/www/sp26/classes/07-abstraction-functions-rep-invariants/).
Related: [Contracts](../KNOWLEDGE/contracts-and-invariants.md), [Verification](../SKILLS/engineering-verification/SKILL.md), [Debugging](hypothesis-debugging.md).
