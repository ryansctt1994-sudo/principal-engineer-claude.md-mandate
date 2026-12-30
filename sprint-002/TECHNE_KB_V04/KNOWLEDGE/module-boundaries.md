# Module boundaries and trade-offs
When to load: software architecture, replacing a component, decoupling subsystems, refactoring or considering a monolith.
Standing: established design principles with practical decision checklist; no v0.3 architecture efficacy benchmark.

A useful boundary hides a design decision likely to change, exposes a stable observable contract, and keeps responsibility coherent. Split by independently varying policy, data representation, external dependency or lifecycle when it improves reasoning or replaceability. Do not split solely to increase the number of modules. A cross-process boundary adds costs that an in-process function boundary does not: serialization, latency, partial failures, coordination, operational burden.

Testable proposals:
- Replacement: can a new representation pass the same public contract and regression suite?
- Change isolation: does a stated change require modifying fewer unrelated components or violating fewer contracts?
- Failure containment: do specified failure modes preserve unaffected behavior?
- Cost: measure work, dependencies, latency or maintenance burden using representative workloads, not module count.

Counterexample: ring buffer vs tuple FIFO can hide representation differences under the same abstract sequence. The finite example demonstrates contract comparison, not real-world modularity superiority. For a small program, one well-structured module may be best. Begin with the existing code and change only when evidence supports the boundary.

Source: [Parnas (1972), On the Criteria To Be Used in Decomposing Systems into Modules](https://experts.mcmaster.ca/scholarly-works/2169027).
Related: [Contracts](contracts-and-invariants.md), [behavior-preserving change](../PATTERNS/behavior-preserving-change.md), [finite queue](../EXPERIENCE/finite-queue.md).
