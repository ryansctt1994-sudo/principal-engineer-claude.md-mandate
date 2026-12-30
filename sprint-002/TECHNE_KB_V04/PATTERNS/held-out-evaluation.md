# Honest scores for something you also built
When to load: reporting accuracy of a classifier, matcher, heuristic or prompt; choosing a threshold; "can I trust my own test score?"
Standing: standard methodology; the worked case is ours.

**Principle.** A score predicts only what its test cases resemble, and each look at the test set uses some of it up.

**Steps**
1. Write the test set before the code, on other topics than the development set. Store its hash.
2. Freeze the code, run once, keep that copy and that number.
3. Later versions get new numbers, marked "not held-out".
4. Add data that someone else labelled. Set thresholds on *its* training part only.
5. Add generated cases with an independent way to the answer.
6. Report next to accuracy: simple baselines, how often it abstains, how often it raises a false alarm, and the uncertainty. 84 cases give about ±8 points.

**Worked case** (claimalign 0.1.0): each check showed what the one before had hidden.

| Check | Result |
|---|---|
| development set | 92% right |
| our own held-out set, new topics | 82% right; contradictions found: 75% |
| expert-labelled outside data | contradictions found: 25% |
| 20,000 generated number pairs | 26% wrong |

A held-out set by the same author has the author's blind spots: no pair had two neighboring decimals, and our sentences had 7 words at the median, the outside ones 28.

**Trade-offs.** Outside data fits the task less well; own data flatters. Report both.

**Failure modes**: fixing the misses and quoting the new score as held-out; the same source in training and test data (leakage was found to affect at least 294 papers in 17 fields); peeking many times, for which a reusable holdout exists.

Sources: [Kapoor and Narayanan, 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10499856), [Dwork et al., 2015](https://arxiv.org/abs/1506.02629), [Geifman and El-Yaniv, 2017](https://arxiv.org/abs/1705.08500).
Related: [Claim alignment](../EXPERIENCE/claim-alignment.md), [retrieval evaluation](../KNOWLEDGE/retrieval-evaluation.md), [testing experience](../EXPERIENCE/testing.md), [test the test](test-the-test.md).
