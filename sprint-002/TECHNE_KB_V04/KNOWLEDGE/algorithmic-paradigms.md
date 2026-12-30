# Algorithmic paradigms and data-structure selection
When to load: new algorithm, slow query, scheduling, combinatorial optimization, choice of container.
Standing: foundational engineering synthesis; exact worked example in this collection.

**Principle:** Start with the problem's operation model and structure, not a preferred algorithm. Identify input size, update/query mix, ordering, dependencies, admissible approximation, memory ceiling, and whether worst-case or typical complexity matters.

| Structure or approach | Use when | Main caveat |
|---|---|---|
| Hash table/set | Membership and key lookup, unordered | Expected constant-time operation under suitable hashing; collision and memory costs |
| Sorted array / binary search | Repeated ordered queries on mostly static data | O(log n) search; middle insertions still O(n) with shifting |
| Heap | Repeated minimum/maximum rather than arbitrary search | O(log n) insert/remove root; arbitrary search usually linear |
| Prefix sums | Many static range sums | O(n) setup, O(1) query, expensive updates; arithmetic precision matters |
| Fenwick/segment tree | Frequent indexed updates and range aggregates | Define algebra and query/update operations; added complexity |
| Greedy | Local choice can be proven compatible with a global optimum | A plausible greedy rule is not proof; try exchange counterexamples |
| Dynamic programming | Overlapping ordered subproblems, an adequate state | State must preserve future-relevant information; state space may explode |
| Backtracking / branch-and-bound | Exact combinatorial search | Pruning must preserve every feasible optimum; worst-case exponential |
| Divide-and-conquer | Independently solvable subproblems and cheap combine | Recurrence and overhead determine actual value |

**Reasoning recipe:** Formalize objective, construct a brute-force or direct baseline, look for reusable state or monotone order, prove the reduction/recurrence, then compare actual resource use. Include input validation and boundary cases. Complexity describes growth under a stated model, not observed timing.

**Common failure:** applying unweighted scheduling greedy selection to weighted profit; memoizing an incomplete state; treating expected lookup as guaranteed constant time; replacing simple arrays with infrastructure without workload evidence.

Sources: [MIT 6.006 course](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/pages/syllabus/), [MIT lecture 15](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/9eb3e9a51a7b5b60b0f67c2277f8b0ee_MIT6_006S20_lec15.pdf), [Princeton weighted scheduling](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/06DynamicProgrammingI-2x2.pdf).

Related: [Graph algorithms](graph-algorithms.md), [algorithm-selection skill](../SKILLS/algorithm-selection/SKILL.md), [cost model](../PATTERNS/cost-model.md), [worked scheduling case](../EXPERIENCE/weighted-scheduling.md).
