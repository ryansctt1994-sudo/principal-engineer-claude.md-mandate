# Distributed systems: failure, order and retries
When to load: remote calls, webhooks, queues, several agents or machines, keeping two stores in step; "it timed out, can I send it again?"
Standing: source-derived. Only the retry rule was exercised locally, in a simulation. Not a guide to consensus or replication.

**Three facts**
1. *No answer is not a "no".* A lost request and a lost reply look the same to the caller. The work may be done.
2. *There is no shared "now".* What can be known is order: A came before B if news of A could have reached B. Otherwise they are concurrent, and comparing clock times does not settle it.
3. *Parts fail one at a time*, and the rest must decide what to do.

**Rule for retries.** The caller picks one key per intended action and sends the same key with every attempt. The receiver stores the key and the effect in one transaction, and answers a repeat without doing it again. 1,000 payments over a network that loses one message in five:

| | Never made | Made twice |
|---|---:|---:|
| no retry | 179 | 0 |
| retry without a key | 0 | 210 |
| retry with a new key each time | 0 | 210 |
| retry with the same key | 0 | 0 |

**Also**
- Confirm at the ends. Only the application knows whether the job is done; checks further down save effort but do not replace that one (the end-to-end argument).
- Wait longer after each failure, up to a cap, with a random part; retries add load to a service that is already struggling.
- Order events by a sequence number from one writer or by versions, not by wall-clock time.
- Give each piece of state one owner. Every other copy carries the version it was made from.

**Trade-offs.** Keys must be stored, and when they expire a late retry becomes a duplicate. One machine with a transactional store avoids most of this; add machines only when one is not enough.

**Failure modes**: the key is made inside the retry loop; it is kept only in memory; it is stored separately from the effect; the same key arrives with a different request and is not refused.

Example: [idempotent retry](../EXAMPLES/idempotent-retry/retry.py).
Sources: [Lamport, 1978](https://amturing.acm.org/p558-lamport.pdf), [Saltzer, Reed and Clark, 1984](https://web.mit.edu/Saltzer/www/publications/endtoend/endtoend.txt), AWS on [idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) and [backoff](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter).
Related: [Concurrency control](concurrency-control.md), [module boundaries](module-boundaries.md), [durable append](../PATTERNS/durable-append.md).
