"""Compare two claims. align() returns a Verdict: one of seven labels, or None when the methods
available do not support any of them. Every verdict lists its reasons."""
from __future__ import annotations
import re
from dataclasses import dataclass, field
from typing import Callable, Optional
from . import quantity
from .claim import Claim, norm, words

LABELS = ("equivalent", "contradictory", "compatible", "different_scope", "conditional", "revised", "insufficient")
ANTONYMS = [set(map(norm, a.split())) | {"|"} | {"~" + norm(w) for w in b.split()} for a, b in (
    ("increase increased rise rose grew higher gain improve improved faster", "decrease decreased reduce reduced fall fell lower drop dropped slower worse"),
    ("pass passes passed succeed succeeded completed", "fail fails failed crash crashes crashed"), ("accept accepts accepted allow allows", "reject rejects rejected refuse forbid"),
    ("open opened", "closed close"), ("enabled", "disabled"), ("stable", "unstable crashes crashed degraded"), ("advanced advance", "retreated retreat"), ("fast", "slow"), ("present", "absent"),
    ("verified confirmed", "unverified refuted"), ("merged", "unmerged"), ("ordered order", "unordered"), ("fresh", "stale"))]
CONTRASTS = [set(map(norm, s.split())) for s in ("free paid", "male female", "indoor indoors outdoor outdoors", "single-threaded multi-threaded", "small large billion", "north northern south southern east eastern west western", "production staging test development",
             "train training validation test", "adult adults children infants", "weekday weekdays weekend weekends", "summer winter", "mice rats humans flies", "linux windows macos", "arm x86", "enabled disabled", "urban rural")]
# With these words a limit is itself the claim ("can carry at most 9"), not a bound on a measurement ("took at most 9 s").
RULE = re.compile(r"\b(?:limit(?:s|ed)?|capacity|maximum|minimum|can|cannot|must|allow\w*|accept\w*|support\w*|permit\w*|requir\w*|needs?|holds?|carr(?:y|ies))\b", re.I)
# nli(premise, hypothesis) -> {"contradiction": p, "neutral": p, "entailment": p};  similarity(a, b) -> cosine
NLI = Callable[[str, str], dict]; Similarity = Callable[[str, str], float]

@dataclass(frozen=True)
class Verdict:
    label: Optional[str]
    reasons: tuple[str, ...] = ()
    signals: dict = field(default_factory=dict, compare=False)
    @property
    def abstained(self) -> bool: return self.label is None

def overlap(a: Claim, b: Claim) -> float:
    return len(a.terms & b.terms) / min(len(a.terms), len(b.terms)) if a.terms and b.terms else 0.0
def _antonyms(a: Claim, b: Claim) -> str:
    for group in ANTONYMS:
        left, right = {w for w in group if w[0] not in "|~"}, {w[1:] for w in group if w[0] == "~"}
        for x, y in ((a, b), (b, a)):
            if x.terms & left - y.terms and y.terms & right - x.terms: return f"{min(x.terms & left)} / {min(y.terms & right)}"
    return ""
def _scope_difference(a: Claim, b: Claim) -> str:
    """Both claims name a setting of the same kind, and the settings differ."""
    for group in CONTRASTS:
        x, y = {norm(w) for w in words(a.text)} & group, {norm(w) for w in words(b.text)} & group
        if x and y and not x & y: return f"{min(x)} / {min(y)}"
    for p, s in a.scope:
        for q, t in b.scope:
            u, v = {norm(w) for w in words(s)}, {norm(w) for w in words(t)}
            if p == q and quantity.names(s) and quantity.names(t) and quantity.names(s) != quantity.names(t): return f"{p} {s} / {q} {t}"
            nums = quantity.compare(quantity.quantities(s), quantity.quantities(t))[0]
            if p == q and p != "with" and (nums == "conflict" or (nums != "agree" and u and v and u != v and not (u < v or v < u) and (len(u & v) < min(len(u), len(v))))): return f"{p} {s} / {q} {t}"
    return ""

def align(a: Claim | str, b: Claim | str, nli: NLI | None = None, similarity: Similarity | None = None, *,
          topic: float = .5, cosine: float = .55, sure: float = .8, parallel: float = .2) -> Verdict:
    """Fields first, models second. Conditions, revisions and scopes are read from the wording, because
    a model that sees only the two sentences reports each of them as contradiction or neutral.
    A condition or setting only explains a difference if the rest of the two claims matches, so those
    rules need a word overlap (Jaccard) of at least `parallel`: in long sentences nearly every pair has
    some unmatched "in ..." or "when ...". Thresholds were set on data/dev.tsv; `parallel` also on
    SciFact's training split."""
    try: a, b = (c if isinstance(c, Claim) else Claim.parse(c) for c in (a, b))
    except ValueError as e: return Verdict(None, (str(e),))                                      # too long: abstain
    o = overlap(a, b); cos = similarity(a.text, b.text) if similarity else None
    ab, ba = (nli(a.text, b.text), nli(b.text, a.text)) if nli else (None, None)
    contra = max(ab["contradiction"], ba["contradiction"]) if nli else None; entail = (ab["entailment"], ba["entailment"]) if nli else None
    num, why = quantity.compare(list(a.quantities), list(b.quantities)); opposite = _antonyms(a, b); flips = (a.negated != b.negated) != bool(opposite)
    both = len(a.terms & b.terms) / len(a.terms | b.terms) if a.terms | b.terms else 0.0
    converted = num == "agree" and not {q.text.lower() for q in a.quantities} & {q.text.lower() for q in b.quantities}
    sig = {"overlap": round(o, 3), "cosine": cos, "contradiction": contra, "entailment": entail, "numbers": num, "numbers_why": why, "opposite": opposite, "negation_differs": a.negated != b.negated}
    same_topic = o >= topic or (cos is not None and cos >= cosine) or (nli is not None and max(entail) >= sure)
    def v(label, *reasons): return Verdict(label, tuple(r for r in reasons if r), sig)

    newer = a.stage != b.stage; dated = a.temporal and b.temporal and not set(a.temporal) & set(b.temporal)
    if newer and (same_topic or o >= topic / 2): return v("revised", f"wording marks one claim as {a.stage or b.stage}")   # a revision changes some of the words
    if not same_topic:
        if nli and contra >= sure: return v(None, "models see a contradiction, but the claims share few words")
        return v("insufficient", f"little shared content (overlap {o:.2f}" + (f", cosine {cos:.2f})" if cos is not None else ")"))
    if both >= parallel and (bool(a.conditions) != bool(b.conditions) or (a.conditions and set(map(str.lower, a.conditions)) != set(map(str.lower, b.conditions)))):
        return v("conditional", "a condition is stated: " + "; ".join(a.conditions + b.conditions))
    if dated and (num == "conflict" or flips): return v("revised", f"different dates or versions: {', '.join(a.temporal)} / {', '.join(b.temporal)}")
    setting = _scope_difference(a, b) if both >= parallel else ""
    if setting: return v("different_scope", f"different settings: {setting}")
    if num == "conflict": return v("contradictory", f"numbers exclude each other: {why}")
    if num == "limits": return v("contradictory", f"two different limits are set: {why}") if RULE.search(a.text) and RULE.search(b.text) else v("compatible", f"one limit implies the other: {why}")
    if num == "within": return v("compatible", f"one figure, a limit or a coarser value, allows the other: {why}")
    if converted and both >= .5 and not flips: return v("equivalent", f"same value in other units or words: {why}")   # models misjudge units
    if nli:
        if contra >= sure and num != "agree": return v("contradictory", f"model: contradiction {contra:.2f}")
        if min(entail) >= sure: return v("equivalent", "model: each entails the other")
        if contra >= .5: return v(None, f"model leans to contradiction ({contra:.2f})" + (", but the numbers agree" if num == "agree" else ""))
        if max(entail) >= sure: return v("compatible", "model: one entails the other")
        if cos is not None and cos < cosine and o < topic: return v("insufficient", "related words, no logical relation")
        return v("compatible", "same subject, neither entails nor contradicts")
    if flips and both >= .4: return v("contradictory", f"opposite wording: {opposite or 'negation differs'}")
    if both >= .75: return v("equivalent", "same content words and polarity")
    if num == "agree" and both >= .5: return v("equivalent", f"numbers agree: {why}")
    if a.terms <= b.terms or b.terms <= a.terms: return v("compatible", "one claim adds detail to the other")
    return v(None, "same subject, but wording alone does not settle the relation")
