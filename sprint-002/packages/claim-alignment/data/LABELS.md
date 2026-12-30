# Labels

Each pair gets the first label that applies.

1. **insufficient**: the claims are not about the same question, or one is too vague to compare.
2. **conditional**: one claim holds only under a stated condition (if, when, unless, provided) that the other does not share, and the comparison depends on it.
3. **revised**: one claim replaces the other, by its own words, date or version.
4. **different_scope**: same measure, but a different stated setting, population, dataset or configuration.
5. **contradictory**: same question and setting; both cannot be true.
6. **equivalent**: each says what the other says, allowing for units, rounding and wording.
7. **compatible**: same subject and both can be true, but at least one says something the other does not.

Written and labelled by one author (an AI model, which also wrote the library), so there is no
inter-annotator agreement. `heldout.tsv` was written first, in other subject areas than
`dev.tsv`, and hashed in `FROZEN.sha256` before any library code existed.
Columns: label, claim A, claim B.
