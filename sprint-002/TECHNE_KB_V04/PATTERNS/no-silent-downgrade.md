# No silent downgrade
When to load: configuration, optional checks, security or durability settings, anything with a strict and a lax mode; "a setting was misspelled and nothing complained".
Standing: reusable rule; every case in the table was observed locally, the WAL refusal on an in-memory database.

**Principle.** When a protection cannot be applied, the program must say so. Silence turns a typo into a missing guarantee.

| Seen | What happened | Rule |
|---|---|---|
| `PRAGMA synchronous = FULLL` | became NORMAL, no error | read the setting back |
| WAL refused by the file system | the old mode is returned, no error | check the return value |
| `verify({})` | passed, as if no anchor had been given | malformed is not absent |
| `trust.json` deleted | every limit was lifted | a missing policy is an error, or the strictest policy |
| an unknown kind of write in a crash test | would have been left out of the verdict | compare the record with the real result, or refuse |

**Implementation.** For each protection write four tests: missing, empty, misspelt, refused by the system. In Python, `if anchor:` treats an empty value as absent; write `if anchor is not None:`.

**Trade-offs.** Strictness breaks callers that relied on the lax behavior. Offer a named opt-out (`allow_unsigned=True`) instead of a default that forgives.

**Failure modes**: a warning in a log nobody reads; an opt-out that becomes the usual setting; an error message that does not name the setting.

Related: [Contracts](../KNOWLEDGE/contracts-and-invariants.md), [tamper evidence](../KNOWLEDGE/tamper-evidence.md), [database transactions](../KNOWLEDGE/database-transactions.md).
