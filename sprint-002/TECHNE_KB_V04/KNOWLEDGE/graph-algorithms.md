# Graph algorithms and modeling choices
When to load: reachability, dependency order, routing, connectivity, paths, network-shaped mathematical problems.
Standing: established principles / educational synthesis; no new graph benchmark claim.

First specify directed vs undirected, edge cost semantics, self-loops, multiplicity, disconnected states, and whether a path may revisit vertices. A graph is a representation, not proof that the modeled relationships are correct.

| Goal | First candidate | Precondition / limit |
|---|---|---|
| Reachability, unweighted shortest path | BFS | Unit edge cost for shortest-path claim; adjacency lists O(V+E) |
| Cycle or traversal structure | DFS | Directed cycle detection needs active/finished distinction |
| Dependency order | Topological sort | Ordering exists only for directed acyclic graphs |
| Single-source weighted shortest paths | Dijkstra | Nonnegative edge weights |
| Negative edges, single-source distances | Bellman–Ford | Detect reachable negative cycles; no finite shortest-walk cost for affected vertices |
| Shortest paths on a DAG | Topological relaxation | DAG, even with negative weights |
| Insertion-only connectivity (undirected) | Disjoint set union | Does not solve general directed reachability or arbitrary deletion |
| All-pairs paths on small graph | Floyd–Warshall | O(V³); handle infinities and negative cycles explicitly |

Specify witnesses: a returned path establishes positive reachability, but absence of a path from one search does not prove nonreachability unless the traversal is complete. On tiny graphs, independently compute reachability by fixed-point closure to check traversal; preserve the empty graph and isolated-vertex cases.

Failure mode: a necessary local invariant can accept a globally impossible result (see the actual P01 example). Cycles do not imply reachability from an arbitrary source. Treat graph vertices with the same label carefully.

Sources: [MIT algorithms course](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2008/pages/lecture-notes/), [MIT Dijkstra lecture](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/resources/lecture-13-dijkstra/).
Related: [Discrete math](discrete-math.md), [oracles](../PATTERNS/oracles.md), [testing experience](../EXPERIENCE/testing.md).
