# Bounded FIFO: state exploration and horizon
When to load: history-dependent defects, random sequence tests, bounded model checking.
Standing: locally exercised.
Confidence: high for modeled sequential state space, no concurrency or general performance claim.
Last_verified: 2026-12-30.
Disposition: retain complete finite check and random-horizon caution.
Corrective: yes.

Capacity 3 ring, values {0,1}, three actions put0/put1/get. An abstract tuple supplies outputs/order. Correct queue complete BFS checks 45 reachable paired states, 135 transitions; mutant BFS detects incorrect wrap at the 114th checked transition with a shortest 8-action counterexample: put0 three times, get, put0, get, put0, get. Incorrect head 1 with a cleared slot in logical queue; invariant fails. No shorter violation in the explored model.
24 six-step uniform random traces (144 calls) missed that mutant, since horizon <8. Same seed with 24 twelve-step traces found it in 2/24, first at step 11, 286 executed transitions. Correct control passed both. This intentionally tests a horizon effect, not the intrinsic effectiveness of randomness or equal effort; the mutant was known when designing. The finite DFS/BFS closure claim is limited to the modeled representation, state/action sets and checked contract. No concurrency/liveness claims.

Evidence: [design](../EXAMPLES/finite-queue/DESIGN.md), [exact results](../EXAMPLES/finite-queue/results.json), [five unit tests](../EXAMPLES/finite-queue/tests.txt).
Related: [Model checking](../KNOWLEDGE/invariants-and-model-checking.md), [module boundaries](../KNOWLEDGE/module-boundaries.md), [Testing experience](testing.md).
