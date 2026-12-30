# Choosing a storage structure
When to load: "JSON lines, SQLite or something bigger?", index design, a store that slows down as it grows.
Standing: published trade-off frameworks; the measurements are local and small-scale.

**Principle.** Reads, updates and space pull against each other. The RUM conjecture (unproven, as the name says): a structure tuned for two of them pays with the third. So start from the workload, not from the product.

| Structure | Cheap | Expensive | Fits |
|---|---|---|---|
| Append-only text file | one append; any tool reads it | every lookup reads everything | short logs, exchange, archives |
| Hash index | exact key | ranges and order | caches, duplicate checks |
| B-tree (SQLite, most databases) | keys, ranges, order | scattered page writes | the default for mixed use |
| LSM-tree | many inserts | some lookups, background merging | insert-heavy data whose reads can wait |

**Implementation**
1. List the questions the data must answer, and how often. Estimate the size in a year.
2. Take the simplest structure that answers them at that size. SQLite covers most single-machine cases.
3. Reach it through a few functions, so that it can be replaced.
4. Measure at today's size *and* at the expected one: the order can reverse.

**Measured** (FERRY, median ms per call, files that are reread against SQLite with an index):

| | 100 entries | 10,000 entries |
|---|---:|---:|
| append | 2.6 / 1.2 | 127 / 1.3 |
| find one file's last receipt | not measured | 92 / 0.01 |

**Failure modes**
- An "append" that first rereads the file: each one is cheap, all together grow with the square of the size.
- Choosing for scale nobody has asked for.
- Replacing storage when storage is not the slow part: [profile first](../EXPERIENCE/profile-first.md).

Sources: [Athanassoulis et al., EDBT 2016](https://stratos.seas.harvard.edu/publications/designing-access-methods-rum-conjecture), [O'Neil et al., The LSM-tree, 1996](https://www.cs.umb.edu/~poneil/lsmtree.pdf).
Related: [Algorithm selection](../SKILLS/algorithm-selection/SKILL.md), [cost model](../PATTERNS/cost-model.md), [database transactions](database-transactions.md).
