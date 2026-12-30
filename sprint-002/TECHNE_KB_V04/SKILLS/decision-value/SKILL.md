---
name: decision-value
description: "Select measurements using expected reduction in decision loss minus measurement cost, with explicit hypotheses and likelihoods; use for small controlled decision or experimentation problems."
metadata:
  author: SYMMIND-TECHNE
  version: '0.1.0'
  status: working-local-exploratory-recipe
---
# Decision-relative acquisition
- Separate a model's explanatory information from the decision it supports. State hypotheses, prior, possible measurements, costs and losses.
- Check observational equivalences and whether an extra channel gives information conditional on existing observations.
- For a small discrete model, compute expected posterior minimum risk by exact enumeration. Compare EVSI (gross expected risk reduction) and net value with cost.
- Include stop/no-measurement as a choice; use a finite-horizon dynamic program to value later measurements and allow stopping.
- Test at least an informative but action-irrelevant observation, an independent nuisance channel, and cost/model changes that reverse the selected approach.
- Probe only synthetic or explicitly authorized systems; account for intervention cost and model assumptions. Active probing is not automatically better.
- For noisy sequential benchmark comparisons, use paired episode/block inference. An empirical fixed-heuristic dose curve is not Bayes EVSI or proof of equivalence.
Worked example in Synthesis 004 evidence archive: projects/decision-value. Synthesis 004 source registry. Model exact within specified discrete assumptions, not an independently validated agent improvement.

## Use and finish
- Activation: Finite decision problem with competing hypotheses, action losses and candidate measurements.
- Failure / recovery: If likelihoods or costs are unsupported, run sensitivity analysis or ask for clarification; refrain from unwarranted optimality claims.
- Termination: Stop when expected net improvement is nonpositive within modeled horizon or budget is exhausted.
- Evidence: [decision-value ](../../EXPERIENCE/decision.md). See SOURCES.md for original archive and project paths.
