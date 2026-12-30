# Contracts, abstraction functions and invariants
When to load: APIs, domain models, refactoring, mutable state, module boundaries, formal assurance.
Standing: established software construction concepts.

- **Precondition:** assumptions on the caller/input.
- **Postcondition:** expected result and effects for allowed inputs. Include error behavior, ordering, mutation, and equality semantics as relevant.
- **Representation invariant:** condition valid internal states must maintain; establish at construction and preserve at each operation.
- **Abstraction function:** mapping from the concrete representation to abstract values. Two different internals may represent the same abstract value.
- **Information hiding:** clients depend on specified behavior rather than internal representation.

Example: a bounded FIFO can be implemented by a list or a ring buffer. The abstract value is the ordered sequence of queued items. Concrete ring-buffer invariants constrain capacity, count and indices; the observable contract describes enqueue/dequeue outputs and overflow behavior. Tests should compare abstract values, not private array layouts. An implementation replacement must accept at least old legal inputs and provide at least the old guarantees for those inputs; compatibility can also require preserving error and performance contracts.

Common failures: exposing mutable internals through aliases, mixing an invariant with a one-time postcondition, specifying internal design instead of desired behavior, or assuming type checks cover semantic constraints.

Verification approach: test construction, state transitions and invalid inputs; preserve negative controls; prove equivalence only for specified scope. Formal models do not establish implementation correspondence by themselves.

Sources: [MIT specifications](https://web.mit.edu/6.102/www/sp26/classes/04-specifications/), [designing specifications](https://web.mit.edu/6.102/www/sp26/classes/05-designing-specs/), [abstract data types](https://web.mit.edu/6.102/www/sp25/classes/06-abstract-data-types/), [abstraction functions](https://web.mit.edu/6.102/www/sp26/classes/07-abstraction-functions-rep-invariants/).
Related: [small changes](../PATTERNS/behavior-preserving-change.md), [engineering verification](../SKILLS/engineering-verification/SKILL.md).

Advance to [finite model checking](invariants-and-model-checking.md) and [module boundaries](module-boundaries.md) when the history or component boundary matters.
