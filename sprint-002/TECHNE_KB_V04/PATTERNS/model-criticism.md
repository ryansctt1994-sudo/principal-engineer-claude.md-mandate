# Scientific model criticism
When to load: proposing a scientific explanation, fitting model parameters, interpreting negative results or claiming discovery.
Standing: locally exercised prior synthetic aliasing experiment; current checklist is synthesized guidance.

1. Define the target phenomenon, observation map, latent variables and parameter ranges. Separate measured values from inferred states.
2. State a falsifiable claim before evaluation: which observation, threshold or counterexample changes the conclusion?
3. Check identifiability. Can competing models produce the same observable outcomes? Check actual assumptions including nuisance variables, correlations and calibration.
4. Use fixed baselines, plausible alternatives, nonidentifiable and no-signal controls, and independently held-out evaluation where feasible. Avoid reusing data to tune and validate the same claim.
5. Inspect parameter sensitivity and scope, including boundary values, unexpected regimes and costs of extra observations.
6. Distinguish model fit, mechanism, generalization, decision utility and actual deployment. Preserve failed predictions and inconclusive comparisons.

Worked case: in Synthesis 003, observation of generated audit residual x = constant + state + bias + noise (after estimated calibration) cannot distinguish temporary inversion (state −1, bias 0) from nominal state +1 with bias −2. Matched seeds produce 256 pairs with identical available histories. The latent states differ; no function of that history can distinguish the paired worlds. A separate measurement sensitive to the nuisance bias changes the observation map, while a bias-insensitive channel does not. In S004, a new dose experiment yielded a further improvement from 24 to 96 reference observations, contradicting a simple plateau interpretation. Additional observations can be costly and may not change optimal action. This is scoped identifiability, not a theorem about all physical or causal models.

Evidence: [Recovery experience](../EXPERIENCE/recovery.md), [Decision experience](../EXPERIENCE/decision.md), original Synthesis 003 experiment and Synthesis 004 post-hoc reconciliation and new dose sweep in [sources](../SOURCES.md).
Related: [Identifiability](../KNOWLEDGE/identifiability.md), [Statistics](../KNOWLEDGE/statistics.md), [Counterexamples](counterexample-reasoning.md).
