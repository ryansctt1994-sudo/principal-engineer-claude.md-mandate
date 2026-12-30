---
name: sequential-recovery
description: "Build and compare simple sequential correction methods for drifting audited streams; use when a learner must recover from changes without overreacting to noisy evidence."
metadata:
  author: SYMMIND-TECHNE
  version: '0.1.0'
  status: working-local-exploratory-recipe
---
# Sequential recovery
- Specify what changed: target state, feedback relation, observation noise, or calibration. Do not assume they are distinguishable.
- Predict first; update only from observations actually available at that time. Keep audit schedules and initial state identical across methods.
- Compare a frozen no-change policy, cumulative history, short window, exponentially weighted average, and a directional evidence accumulator.
- Test outliers and short-lived changes separately. Clipping can prevent extreme single observations from flipping the state, but may delay genuine correction.
- Report stable-state false switching, accuracy, recovery latency, and censored recovery failures together. Avoid interpreting a state estimate as direct proof of cause.
- Construct observationally equivalent scenarios with distinct target states to find information limits. Additional observations must genuinely distinguish the candidate explanations; count extra measurement costs and test wrong-channel and stale-channel controls.
- Use the prior streaming-statistics module for calibration and mergeable episode summaries.
- Treat evidence-accumulator settings and reference sampling rates as workload-dependent; no universal default or safety claim.
Worked example in Synthesis 004 evidence archive: projects/adaptive-recovery. CUSUM/EWMA/adaptive-memory inspiration in SOURCE_REGISTRY.md. No formal ADWIN implementation and no independent efficacy trial.

## Use and finish
- Activation: Drifting or noisy audited stream with a defined state and observation contract.
- Failure / recovery: If explanations are aliased, abstain from causal certainty and seek discriminating evidence; if false switching is high, compare clipping/short memory trade-offs.
- Termination: Report accuracy, switches, missed segments and delay; retain both methods if trade-off unresolved.
- Evidence: [sequential-recovery ](../../EXPERIENCE/recovery.md). See SOURCES.md for original archive and project paths.
