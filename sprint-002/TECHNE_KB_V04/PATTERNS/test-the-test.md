# Test the test
When to load: building a harness, simulator, benchmark, fuzzer or mutation run; trusting a report of "no problems"; "would my test catch the bug?"
Standing: locally exercised; rules 2 to 4 each follow from a mistake of ours.

**Principle.** A tool that reports no problem must first show that it can see one.

1. **Known bad must fail.** Run the tool on something broken on purpose. SQLite with syncing off failed 26,444 of 32,461 crash states; had it passed, the simulator would have been blind.
2. **Known good must pass, in the same harness.** A mutation run copies the code, breaks it and expects the tests to fail. Our copy once lacked a folder the tests needed, so *every* mutant would have counted as caught. Run the unbroken copy first.
3. **Check completeness.** Compare what the instrument recorded with what happened. Our tracer now rebuilds each file from its own log and gives no verdict if the result differs.
4. **Get a second opinion.** Write a small, separate, obviously correct version and compare on generated inputs. Twenty lines in exact fractions showed that a library judged one number pair in four wrongly, which its 168 hand-written cases had not shown.
5. **Compare like with like.** Interleave the variants in one run; report ratios and the spread, not one absolute time.
6. **Run it twice.** Fixed seeds, explicit tie-breaks, compare the output byte for byte.

**Mutation testing** makes small faults and counts how many the tests notice. Read each survivor: it is a missing test or a change without effect.

**Trade-offs.** Controls cost about as much as the test. Spend it where a false "all fine" would be believed.

**Failure modes**: the second implementation copies the first one's idea and so its mistake; controls so broken that anything would notice them.

Sources: McKeeman, Differential testing for software, Digital Technical Journal 10(1), 1998 (known through later work, not read); [DeMillo, Lipton and Sayward, 1978](https://users.cs.northwestern.edu/~chrdimo/teaching/eecs396-w19/16.pdf).
Related: [Oracles](oracles.md), [held-out evaluation](held-out-evaluation.md), [verification skill](../SKILLS/engineering-verification/SKILL.md).
