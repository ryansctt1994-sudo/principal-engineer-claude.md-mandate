---
name: durable-state
description: "Make a save, log, ledger or database write survive crashes, power cuts, retries and concurrent writers; use when writing or reviewing code whose stored state others rely on."
metadata:
  status: locally-exercised-example
  evidence: Chronicle, OMNIS, FERRY and durable-ledger work, sprint 002
---
# Durable state
Activation: code reports something as saved, and someone acts on that.
1. Write the promise in one sentence: what is safe once the call returns, who writes, what may be lost. Ask if it is unclear; it decides the rest.
2. Choose the simplest store that keeps it. One small file: replace by rename. Records, several writers or lookups: SQLite. Own log format: only if plain text is required.
3. Set the durability options, then read them back. A refusal may be silent.
4. Order every write: lock, read what the decision needs, decide, write, sync contents, sync names, unlock, report success.
5. Let the caller send a key, so that a retry after an unclear answer adds nothing.
6. Test each of these: two processes at once; processes creating the store together; random kills; simulated power loss after every operation; a full disk; a half-written last record; a missing, empty or malformed setting or anchor.
7. Include versions that must fail, such as one without `fsync`. If they pass, the test is blind.
8. After each fix, search for the same construct elsewhere, and test every place.
Failure/recovery: if a test loses data, keep the failing state and reduce it before changing code. If a repair needs to modify the store, treat it as a writer. If the platform cannot be tested, say which one and do not claim it.
Termination: the promise, the tests that support it, and the platforms and faults not covered are written down.
References: [Persistent storage](../../KNOWLEDGE/persistent-storage.md), [transactions](../../KNOWLEDGE/database-transactions.md), [concurrency control](../../KNOWLEDGE/concurrency-control.md), [durable append](../../PATTERNS/durable-append.md), [crash-state enumeration](../../PATTERNS/crash-state-enumeration.md), [durability repairs](../../EXPERIENCE/durability-repairs.md).
