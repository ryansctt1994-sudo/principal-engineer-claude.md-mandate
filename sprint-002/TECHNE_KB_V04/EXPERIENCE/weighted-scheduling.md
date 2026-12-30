# Algorithm selection: weighted interval scheduling
When to load: scheduling, greedy counterexamples, dynamic programming, binary search over ordered state.
Confidence: high for exact finite comparison and elementary recurrence under stated assumptions; unmeasured transfer/general performance.
Last_verified: 2026-12-30, independently expressed exhaustive comparison in this knowledge-base edition.
Disposition: retain both the counterexample and the recurrence.
Corrective: yes.

**Attempt:** Maximize weight of a subset of nonoverlapping half-open jobs [s,e), s<e, integer start/end/weight, empty schedule permitted. Earliest-finish greedy maximizes count in the classical unweighted problem; weighted profit changes the objective. With jobs (0,2,1), (2,4,1), (0,4,5), greedy gets 2; optimum is 5.

**Construction:** Sort by finish. Let D[j] be maximum weight for the first j jobs, D[0]=0. For current job j, let p be count of earlier jobs finishing at or before its start. Omitting it gives D[j−1]; including it excludes later-finishing incompatible earlier jobs and permits an optimum drawn from first p jobs. Therefore D[j]=max(D[j−1], w_j+D[p]). Induction establishes exactness for this contract. Binary search finds p on the sorted ends; O(n log n) time including sort, O(n) storage, in an operation-count model ignoring integer bit complexity.

**Observed:** Custom finite enumeration of all multisets of up to five jobs from nine fixed interval/weight types yielded 2,002 cases. DP agreed with an independently expressed pairwise-compatibility subset enumeration on all 2,002, including reversed order; the earliest-finish weighted heuristic disagreed on 1,070. Five example tests passed. This is one designed finite catalogue (not an estimate of real scheduling error rate, independent task transfer, or a speed benchmark). The example outputs objective value, not selected jobs.

**Correction / action:** Before transferring an algorithm, compare the original and new objective/constraints. Retain a simple counterexample and separately prove a new recurrence; test against a small exact representation. Don't infer that greedy is generally poor.

Sources: [Princeton weighted interval scheduling](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/06DynamicProgrammingI-2x2.pdf), [Python bisect](https://docs.python.org/3/library/bisect.html).
Evidence: [example](../EXAMPLES/weighted-scheduling/schedule.py), [recorded results](../EXAMPLES/weighted-scheduling/results.txt), [tests](../EXAMPLES/weighted-scheduling/tests.txt).
Related: [Algorithmic paradigms](../KNOWLEDGE/algorithmic-paradigms.md), [algorithm-selection skill](../SKILLS/algorithm-selection/SKILL.md), [oracle pattern](../PATTERNS/oracles.md).
