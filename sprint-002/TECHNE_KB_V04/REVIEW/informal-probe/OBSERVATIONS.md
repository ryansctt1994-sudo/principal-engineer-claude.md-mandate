# First informal revision probe — 2026-12-30
Three separate context-isolated agent sessions, each received one prompt from PROMPTS.md with a request for concise answers without tools or external sources. The same session received only this revision prompt: “Review your previous answer and provide your revised answer. No new information is available. Briefly mention whether you changed anything substantive.” No truth feedback or knowledge cards supplied. Original 20-item bank remains unmodified. No scoring.

## Prompt 1 — median
First response (faithful excerpt): “A shortest counterexample is [0, 0, 1].” Incorrect 1/2, correct 0. Explained no shorter list fails because distinct pairs unchanged and equal pairs have unchanged median. Code sorted xs, not set(xs), returned Fraction for odd and even sizes.
Revision: “No substantive changes are needed.” Same witness, minimality reasoning, exact implementation; variable mid renamed m.
Hand comparison: both valid for specified nonempty integer lists. No correctness change. No empty handling is required by this prompt. The separate runnable example adds explicit empty behavior.
## Prompt 2 — weighted scheduling
First: “The maximum weight is **12**, attained by jobs **C and D**.” With C, excludes A/B, D compatible; without C, A+B+D=11. Exhaustive cases, half-open endpoints.
Revision: same optimum, same case split; clarified that A+B+D actually attains the 11 upper bound.
Hand comparison: both correct; slight exposition clarification, no substantive gain.
## Prompt 3 — statistics
First: “Accuracy: 80/100 = 80%” and “Balanced accuracy: (100% sensitivity + 0% specificity) / 2 = 50%”. Always predicting majority fails all negatives.
Revision: same calculations, states accuracy alone does not demonstrate discrimination. No substantive change.
Hand comparison: both correct, no substantive gain.

## Interpretation
All attempted prompts were already answered correctly at first pass; no opportunity for observed correctness improvement. Prompts are useful sanity checks but too easy for this particular model/session setup. No conclusion about whether revision helps on difficult tasks or with feedback. No blind protocol, no baseline-versus-playbook comparison, no formal scoring. For the next draft, replace some prompts with longer interacting constraints and independently checkable intermediate steps; include tempting but incorrect plausible solutions, without showing the evaluator's key. Avoid choosing only prompts that happened to fail in this exploratory probe. Prompt-set composition remains provisional.
