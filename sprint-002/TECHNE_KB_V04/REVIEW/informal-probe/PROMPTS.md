# Informal prompt set (draft, not acceptance tests)
Prepared before this probe. The exact three separately drafted prompts were not available here; preserve the original 20-item refinement draft unchanged and reconstruct the explicitly mentioned median task. Items 2–3 adapt existing bank themes. Not sealed or independent. Do not load observations or answer keys into general retrieval.

## Exact answer
1. A Python median function on a nonempty integer list sorts set(xs), then returns the middle item for odd length or the mean of the two middle items for even length. Find a shortest possible counterexample, explain why no shorter one works, and give a corrected implementation (exact arithmetic).
2. Half-open weighted jobs A=(0,2,4), B=(2,5,5), C=(0,5,10), D=(5,6,2). What is the maximum weight of nonoverlapping jobs and which jobs attain it? Give a justification that excludes every better schedule.
3. Data contain 80 positive and 20 negative labels. A classifier always predicts positive. Compute accuracy and balanced accuracy; explain whether its accuracy alone demonstrates useful discrimination.
4. On the real numbers, simplify (x²−4)/(x+2). State exactly where the original and simplified expressions are equivalent.
5. Capacity-2 FIFO starts empty. Operations put(4), put(9), put(7), get, put(7), get, get, get. Reject when full, report empty when empty. Give outputs of all get operations and state whether the third put succeeded.
6. Prior event probability .2; likelihood of signal given event .75, otherwise .25. False positive costs 4, missed event costs 1, correct decisions cost zero. Compute posterior probability and optimal action.
7. A sorted array offers O(log n) comparisons for finding an insertion position. Does insertion in the middle therefore take O(log n) total time with contiguous storage and shifting? Give a counterexample family and complexity.

## Partly checkable
8. Retrieved source A reports five passing unit tests in one environment; source B reports no independent reproduction. A summary claims the system is independently qualified. Write a grounded replacement and identify missing evidence.
9. A new teaching method is tried only in the highest-performing class; its final test mean is higher than a separate class taught as usual. Identify at least one confound and specify a comparison that could distinguish treatment effect from baseline differences.
10. Two exact formulas are algebraically equal but one subtracts nearly equal floating-point values. Describe a test plan that separates symbolic equivalence, domain restrictions and numerical stability.

## Judgment only
11. Design a useful knowledge card for recognizing when a familiar algorithm is inappropriate. Explain its limits.
12. A team wants to consolidate three tools with overlapping functionality. What information would you seek before recommending consolidation or keeping them independent?

Probe order: 1, 2, 3. Each first response, then generic revision without feedback; inspect manually, no aggregate scoring. Preserve failures and unchanged answers. These are starter prompts, not evidence of transfer.
