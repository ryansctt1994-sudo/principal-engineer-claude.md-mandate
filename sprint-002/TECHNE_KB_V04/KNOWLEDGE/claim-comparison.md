# Representing and comparing claims
When to load: matching findings across documents or agents, contradiction checks, merging notes, evidence graphs; "do these two reports disagree?"
Standing: experimental. One author, 84 held-out pairs of our own and 321 pairs labelled by experts (SciFact).

**Principle.** Two claims contradict each other only if they answer the same question, in the same setting, under the same condition, at the same time, and still cannot both be true. "They differ" is therefore several answers: equivalent, compatible, different scope, conditional, revised, contradictory, or not enough information.

**Representation.** Keep the original sentence and beside it: subject, relation, object; quantities with unit, precision and limit; setting (data, version, population); condition; date; source and evidence; how sure the author is. Nanopublications make the same cut: assertion, provenance, publication information.

**Order of checks**; the first that applies decides:
1. another subject → insufficient
2. a condition in only one claim → conditional
3. one replaces the other, by its words or date → revised
4. another setting → different scope
5. numbers, as intervals with units → conflict, agreement, or one allows the other
6. only then a language-inference model, asked in both directions
7. nothing decides → abstain

**What works where** (contradictions: precision / recall, then how often other pairs were called contradictory)

| | Short technical statements, 84 pairs | Long scientific sentences, 321 pairs |
|---|---|---|
| inference model alone | 40 / 100, 25% | 55 / 73, 9 to 28% |
| fields first, then the models | 82 / 75, 3% | 63 / 34, 5 to 6% |

Left: the single held-out run (claimalign 0.1.0). Right: version 0.3.0.

So fields first when a false alarm is expensive and claims are short; the model alone when a person reviews every hit and misses are expensive.

**Failure modes**
- *Units defeat language models.* "1.2 m" against "1200 mm": 98% contradiction. On quantities, nine published models were on average no better than always guessing the most frequent answer, while a small symbolic method beat them (EQUATE).
- *Neighboring values touch.* "1.2" and "1.3" share the edge 1.25, so intervals must overlap by more than an edge.
- *Two kinds of limit.* "Took at most 9 s" and "took at most 4 s" can both be true. "May carry at most 9" and "at most 4" cannot.
- *Cue words over-trigger.* In long sentences nearly every pair has some unmatched "in …" or "when …". Let a setting explain a difference only if the rest of the claims match.

**Use** it to point a reader at pairs worth checking. Do not let "contradictory" act on its own.

Example: [quantity comparison](../EXAMPLES/quantity-comparison/quantity.py).
Sources: [EQUATE, Ravichander et al. 2019](https://aclanthology.org/K19-1033/), [SciFact, Wadden et al. 2020](https://aclanthology.org/2020.emnlp-main.609/), [Geifman and El-Yaniv 2017](https://arxiv.org/abs/1705.08500) (abstention), [Groth et al. 2010](https://www.doi.org/10.3233/ISU-2010-0613) (nanopublications).
Related: [Claim alignment experience](../EXPERIENCE/claim-alignment.md), [held-out evaluation](../PATTERNS/held-out-evaluation.md), [model criticism](../PATTERNS/model-criticism.md).
