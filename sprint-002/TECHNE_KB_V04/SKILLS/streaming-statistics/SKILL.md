---
name: streaming-statistics
description: "Build stable one-pass and mergeable mean/variance summaries for numerical streams; use when batches don't fit comfortably in memory or summaries must be combined."
metadata:
  author: SYMMIND-TECHNE
  version: '0.1.0'
  status: working-local-recipe
---
# Streaming statistics
- Define population versus sample variance and input representation.
- Start with an existing accurate batch reference (statistics.pvariance) and test against exact rational arithmetic on small float data.
- Use a shifted local origin and Welford-style update; keep count, origin, centered mean and centered second moment.
- Combine summaries using a pairwise centered-moment merge, preserving counts; compare different chunkings and orderings.
- Stress large offsets with small dispersion, constants, invalid inputs and overflow. Numerical tolerance concerns the received binary floats, not lost precision in an original source.
- Keep robust batch alternatives when streaming/merging is not needed. Report arithmetic and actual throughput separately.

Worked example in Synthesis 004 evidence archive: projects/streaming-stats. Locally tested; no universal floating-point guarantee and no agent-harness efficacy trial. Original code and procedure informed by Chan–Golub–LeVeque, Welford and Pébay; see SOURCE_REGISTRY.md.

## Use and finish
- Activation: Streaming or mergeable summary with finite numerical observations.
- Failure / recovery: If cancellation/overflow occurs, rescale or choose a suitably precise reference and reject unsupported inputs.
- Termination: Batch reference agrees within declared scope, merge order and invalid inputs checked.
- Evidence: [streaming-statistics ](../../EXPERIENCE/streaming.md). See SOURCES.md for original archive and project paths.
