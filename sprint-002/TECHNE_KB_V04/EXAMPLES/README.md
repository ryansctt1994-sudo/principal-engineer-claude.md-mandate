# Runnable knowledge
When to load: need concrete executable implementation. Python standard library. Core implementations copied from Synthesis 004; streaming example tests newly written to be standalone; no background runtime.
- streaming-stats/stats.py: finite float streams → Moments; run from that directory: python3 -m unittest -v. Expected 5 tests pass; empty, overflow, merge and large-offset cases. Do not assume arbitrary representability.
- adaptive-recovery/recovery.py: noisy sequential audit proxy → state estimate; instantiate Sequential(clip=2), feed four -1 values then four +1 values; expect states -1 and +1 at block ends. Nonfinite values rejected in Sequential. Not causal identification.
- decision-value/decision.py: exact discrete prior/likelihood/loss → risk/EVSI; run python3 decision.py in an isolated copy to write decision_results.json. Expect reference one-sample EVSI 0, active .20, insensitive 0. Hypothetical assumptions.
Full experiment generators, raw outputs, replay manifests and complete tests are in the evidence archive listed in SOURCES.md, not duplicated here.

## v0.2 examples
- [Weighted scheduling](weighted-scheduling/schedule.py): run python3 schedule.py and python3 -m unittest -v from that directory. Inputs integer half-open interval triples; output optimum weight, empty allowed. Expected DP agreement 2,002/2,002 and five tests; greedy mismatches are deliberately retained. O(n log n) modeled work; no wall-time claim.
- [Failure reduction](failure-reduction/duplicate_sum.py): run python3 duplicate_sum.py and python3 -m unittest -v from that directory. Positive-integer lists; known incorrect sum; expected reduced [7,7] and four tests. Pure local deterministic example, not a general system.

## v0.3 additions (local worked examples, not a runtime)
- [Retrieval diagnostic](retrieval-check/DESIGN.md): from retrieval-check, python3 retrieval.py and python3 -m unittest -v. Frozen 41-card corpus archive from v0.2, 26 query cases, 5 tests. Output results.json and results.txt; the former contains every ranking. Two lexical views, not embedding retrieval. Corpus archive is historical input, not active memory.
- [Finite queue](finite-queue/DESIGN.md): python3 queue_model.py and python3 -m unittest -v; five tests, 45 correct states/135 transitions and shortest eight-action counterexample. Sequential scope.
- [Symbolic equivalence](symbolic-equivalence/DESIGN.md): python3 symbolic_cases.py and python3 -m unittest -v; five tests. Uses SymPy 1.14.0, existing in local environment, standard library Decimal and Fractions. Expected known cube-sum identity and numerical cancellation counterexample.
- [Skill shape](skill-shape/check_shape.py): python3 check_shape.py and python3 -m unittest -v; three tests, 10 cards in v0.3, 11 since v0.4. Requires PyYAML (local 6.0.3), only basic format shape, not actual runtime loading. 
- The 20-item feedback revision draft is held in REVIEW/refinement-pilot, not an executable example, and is not scored. Keep reviewer answers out of normal knowledge retrieval.

## v0.3.1 addition
- [Median duplicates](median-duplicates/median_demo.py): from median-duplicates, run python3 median_demo.py and python3 -m unittest -v. Exact integer-input median with Fraction output; empty input raises ValueError. Exhaustive 363 ordered lists of lengths 1–5 over {0,1,2}, 196 buggy mismatches and no corrected mismatches; 5 unit tests. The small-domain standard-library reference uses exactly representable halves; not a float-precision guarantee outside this domain. Minimal example [0,0,1]. The informal probe stays in REVIEW/informal-probe and is not working knowledge.

## v0.4 additions
Each folder: run the script, then python3 -m unittest -v. Standard library only, Python 3.9 or later, no timing-dependent results.
- [Crash states](crash-states/crash_states.py): every state a power cut can leave for four ways to save a file. Expected: only temp file, sync, rename, directory sync is neither torn nor lost. 4 tests. A model of a disk, not a test of yours.
- [Lost update](lost-update/lost_update.py): two workers interleaved exactly, on SQLite in WAL mode. Expected counts 1, 2, 2, 2. 4 tests.
- [Idempotent retry](idempotent-retry/retry.py): 1,000 payments, one message in five lost, fixed seed. Expected: only retry with the same key makes each payment once. 2 tests.
- [Quantity comparison](quantity-comparison/quantity.py): two written quantities as exact intervals with units and limits. 6 tests. Reads a number and a unit, not sentences.
- [Embedding retrieval](embedding-retrieval/DESIGN.md): python3 score.py scores stored cosines on the v0.3 corpus; needs the retrieval-check folder beside it. 5 tests. embed.py recomputes the cosines and needs numpy, onnxruntime, tokenizers and the model.
