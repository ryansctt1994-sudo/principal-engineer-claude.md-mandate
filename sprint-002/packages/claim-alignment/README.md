# claimalign 0.3.0 (prototype)

Compares two technical claims and says how they relate, with reasons, or abstains.

```python
from claimalign import align
v = align("Commits take 1 ms on NVMe drives.", "Commits take 9 ms on spinning disks.")
v.label     # 'different_scope'
v.reasons   # ('different settings: on NVMe drives / on spinning disks',)
```

Labels: `equivalent`, `contradictory`, `compatible`, `different_scope`, `conditional`, `revised`, `insufficient`, or `None` when the methods do not settle it. Definitions: `data/LABELS.md`.

The rules need only Python 3.9+. Two optional models improve the result: an NLI model (does A contradict or imply B?) and sentence embeddings (same subject?).

## Should you use it?

| Your claims | Use |
|---|---|
| Short statements with numbers, units, settings, conditions or versions | this library, with both models |
| Long sentences from papers, and you want to find as many contradictions as possible | plain NLI, with a person reading the hits |
| Anything where a wrong "contradiction" acts on its own | neither |

It is not integrated with FERRY or WEAVER. The evidence below supports a trial as a reviewer's aid, not as a gate.

## Results

**1. Held-out pairs** (84 pairs, 12 per label, other subject areas than the development set). Percent. "False disagreement" is the share of non-contradictory pairs called contradictory.

| Method | Accuracy (95% CI) | Answered | Contradiction precision / recall | False disagreement |
|---|---:|---:|---:|---:|
| always "compatible" | 14 (7–21) | 100 | – / 0 | 0 |
| FERRY auditor v0.1 | 25 (17–35) | 100 | 23 / 50 | 28 |
| word overlap | 25 (17–35) | 100 | – / 0 | 0 |
| embeddings only | 27 (18–37) | 100 | – / 0 | 0 |
| NLI only | 42 (32–52) | 100 | 40 / 100 | 25 |
| claimalign 0.1.0, rules only | 69 (60–79) | 86 | 75 / 50 | 3 |
| **claimalign 0.1.0, rules + both models** | **82 (74–90)** | 94 | 82 / 75 | 3 |

This is the one clean run: version 0.1.0 was frozen first (`eval/frozen_0.1.0/`). Version 0.3.0 scores 85, but it was changed after looking at the misses, so that is not a held-out result.

**2. SciFact dev** (321 pairs with labels from human experts; long sentences from paper abstracts).

| Method | Contradiction precision / recall | F1 | False disagreement: supporting / unrelated evidence |
|---|---:|---:|---:|
| NLI only | 55 / 73 | 63 | 9 / 28 |
| claimalign 0.1.0, rules + both models | 58 / 25 | 35 | 5 / 5 |
| claimalign 0.3.0, rules + both models | 63 / 34 | 44 | 6 / 5 |

**Here the library is worse than plain NLI at finding contradictions.** It raises fewer false alarms and misses two in three. Version 0.1.0 let any "in …" or "when …" phrase in a long sentence explain a difference away. Since 0.2.0 the rest of the claims must match; that threshold was set on SciFact's training split (`eval/choose_parallel.py`), after the dev totals of 0.1.0 had been seen.

**3. Cathedral**: 17 real claim pairs matched by the FERRY auditor. Read by hand, none is a contradiction. The auditor reports 3, NLI 5, this library 0 (3 abstentions).

**4. Generated number pairs** (20,000 pairs such as "at most 9 s" / "0.2 min", judged by a separate implementation in exact fractions).

| Version | Wrong |
|---|---:|
| 0.1.0, the held-out version | 26% |
| 0.3.0 | 0 |

**Neither hand-written set showed this.** Versions before 0.3.0 called "0.91" and "0.92" equivalent, "91%" and "91.3%" contradictory, and read "at least 3 km" as a place. The repair changed 1 of the 168 hand-written predictions, so the 82% above says little about numbers.

Models alone fail in a specific way: NLI gives "1.2 m" against "1200 mm" a 98% chance of contradiction. Numbers, units, settings and revisions are therefore compared by rule before any model is asked.

## Limits

- **One author wrote the pairs, the labels and the library**, and that author is an AI. There is no second annotator. SciFact is the only independent evidence here.
- Seven labels favour this library: NLI can only express four of them. False disagreement is the fairer comparison.
- One text is one statement of at most 1,000 characters; for anything longer the library abstains. Input that is not text raises `TypeError`.
- English only. Revision words, contrasts and units are fixed lists: "is now 500" counts as a revision, "was raised to 500" does not.
- A number is read to its last written digit. "3 s" and "3.4 s" are compatible, "3.0 s" and "3.4 s" contradict; within 5%, rounding counts as equivalent. Counts, 0% and 100% are exact.
- Two different limits contradict only when both sentences state a rule or capacity ("can carry at most 9"). "Under 300 ms" and "under 500 ms" are still read as two settings.
- `Claim.parse` finds subject, relation and object in 135 of 168 development sentences. `align()` does not use those three fields.
- `source`, `evidence` and `hedged` are recorded, not weighed: a hedged claim is compared like a firm one.
- The NLI model takes about 1 s per pair (both directions, 4 cores) and 1.7 GB of memory.

## Reproduce

```bash
python3 -m unittest                         # 24 tests, no dependency (one is skipped without numpy)
python3 examples/quickstart.py              # rules only
python3 eval/evaluate.py heldout            # from stored model scores, no model needed
python3 eval/evaluate.py heldout --frozen   # the held-out result above
python3 eval/number_pairs.py --frozen       # the 26% above; without --frozen, 0

pip install '.[models]'
python3 fetch_models.py models              # 1.5 GB, hashes checked
python3 examples/with_models.py models
```

`evaluate.py external` prints the Cathedral part, and SciFact if `SCIFACT_DIR` points at its [data](https://github.com/allenai/scifact). `score_models.py` recomputes the stored scores. The auditor's answers are stored in `eval/auditor_*.json`; set `FERRY_DIR` to recompute them.

## Provenance

| Item | Source | Licence |
|---|---|---|
| NLI model `roberta-large-mnli` | Facebook AI, [fairseq](https://github.com/facebookresearch/fairseq/tree/main/examples/roberta); file from the Hugging Face S3 bucket | MIT (fairseq) |
| `all-MiniLM-L6-v2`, ONNX | [Chroma's build](https://github.com/chroma-core/chroma) | check at the source |
| SciFact | [Wadden et al. 2020](https://aclanthology.org/2020.emnlp-main.609/) | claims CC BY 4.0, abstracts ODC-By 1.0 |

Neither the models nor SciFact's text are included; `eval/scores_scifact.json` holds identifiers and scores. `eval/scores_cathedral.json`, which quotes 17 claim pairs from the Cathedral package, is left out of this public copy. Only `evaluate.py external` needs it; its results are in `eval/results_external.txt`. The checkpoint is a pickle, so it is read by an unpickler that can only build dictionaries and tensors. This code has no licence yet; that is the owner's choice.

Related work: EQUATE ([Ravichander et al. 2019](https://aclanthology.org/K19-1033/)) found that nine NLI models on average did not beat a majority-class baseline on quantities.
