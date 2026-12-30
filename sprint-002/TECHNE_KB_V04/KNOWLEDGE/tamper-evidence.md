# Tamper evidence: chains, anchors and signatures
When to load: ledgers, receipts, audit logs, signed packages; "prove that nobody changed the log".
Standing: established building blocks; the faults under "Seen" were reproduced locally.

**Principle.** A hash chain shows that a history is consistent, not that it is the original. Whoever can write the file can rebuild the chain or cut its end. That shows only against an *anchor* (entry count and last hash) kept where they cannot reach it. A signature adds who vouched for it, provided the reader already knows the right public key.

| Attack | Chain alone | Chain and outside anchor | Signed, key known beforehand |
|---|---|---|---|
| edit an entry | found | found | found |
| cut the end | missed | found | missed without a newer anchor |
| rebuild the whole chain | missed | found | found |
| put back an older, valid copy | missed | found if the anchor is newer | missed unless versions are checked |
| sign a forgery with one's own key | – | – | found only if the key did not come with the package |

**Implementation**
1. Store the anchor elsewhere, and verify against it.
2. A missing, empty or malformed anchor, policy or signature is an error, not "none given".
3. Put a version number inside signed policy data, remember the highest seen, refuse older ones.
4. One statement, one byte sequence: refuse duplicate JSON keys and other forms that parse to the same thing.
5. Trust a key by its value, not by the name written next to it.

**Seen** in FERRY v0.5: a forged anchor accepted because it *named* its signer `ledger` (rule 5); a deleted `anchor.json` or `trust.json` not reported (rule 2); an older signed policy accepted (rule 3). In Chronicle and FERRY: `{"amount": 999999, "amount": 100}` still verified (rule 4). go-tuf had the rule 3 fault as CVE-2022-29173.

**Trade-offs.** Checking a chain reads all of it, about 0.5 s for 50,000 entries here. A history tree proves a single entry in logarithmic size; it pays off only when others check entries without reading everything.

**Chains and deletion conflict.** Text inside a chained entry cannot be removed without breaking the chain. Store only a hash of anything that may have to go, with a random salt if the text could be guessed.

Sources: [Crosby and Wallach, 2009](https://www.usenix.org/conference/usenixsecurity09/technical-sessions/presentation/efficient-data-structures-tamper-evident), [The Update Framework](https://theupdateframework.io/specification), [CVE-2022-29173](https://nvd.nist.gov/vuln/detail/CVE-2022-29173), [RFC 8032](https://www.rfc-editor.org/rfc/rfc8032.txt).
Related: [No silent downgrade](../PATTERNS/no-silent-downgrade.md), [contracts](contracts-and-invariants.md), [durable append](../PATTERNS/durable-append.md).
