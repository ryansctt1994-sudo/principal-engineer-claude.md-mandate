"""A claim as separate fields. Claim.parse() fills them from one English sentence with patterns, so it
is a best effort; callers with better structure can construct Claim directly."""
from __future__ import annotations
import re
from dataclasses import dataclass, field
from .quantity import YEAR, Quantity, names, quantities, stem

MAX_CHARS = 1000        # one statement, not a document; the longest SciFact evidence has 801
STOP = set("""a an the and or but of to in on at for from with by as is are was were be been being it its this that these those there their they them we our you your i he she his her
has have had do does did will would can could may might should must than then so such also very more most less any some each every all into over under per via about around during after before while
which who whom whose what where only just up out off not no never none nor yes same said say says""".split())
CONDITION = re.compile(r"(?:^|(?<=[\s,(]))(?:only )?(?:if|unless|provided(?: that)?|providing|as long as|assuming(?: that)?|on condition that|only when|when(?:ever)?|once)\s+(?:(?!\.\s|[,;]).)+|^without\s+[^,]*(?=,)", re.I)
NEW = r"\b(?:now|no longer|currently|since then|has since|have since|was changed|been changed|changed to|corrected?|correction|revis(?:e|es|ed|ion)|re-?assess(?:ed|ment)|updated?|supersed\w+|replaced by|retracted|withdrawn|postponed|moved to|has been moved|rerun|re-run|recount|reclassified|upgraded to|downgraded to|rediscovered|no more(?! than))\b|^since (?:release|version|v)|^as of "
OLD = r"\b(?:initially|originally|formerly|previously|earlier|used to|at first|was first|were first|first (?:run|count|estimate|report|measurement|version|draft)|original (?:report|estimate|plan)|was thought|planned to|until (?:19|20)\d\d|until (?:version|release) )\b"
EVIDENCE = re.compile(r"\b[0-9a-f]{12,64}\b|\b(?:doi:|https?://)\S+|\b(?:Table|Figure|Fig\.|Section)\s*\d+|\b[\w./-]+\.(?:md|json|csv|py|txt|pdf|zip|log)\b", re.I)
HEDGE = re.compile(r"\b(?:may|might|could|possibly|probably|likely|suggests?|appears?|seems?|suspected|unverified|reportedly|believed?|estimated?)\b", re.I)
NEGATION = re.compile(r"\b(?:not|no|never|none|cannot|neither|nor|without|zero)\b|n't\b", re.I)
VERSION = re.compile(r"\b(?:v|version |release )(\d+(?:\.\d+)+)\b", re.I)
SCOPE = re.compile(r"\b(in|on|at(?!\s+(?:least|most)\b)|for|under|with|among|using|during|across|within)\s+((?:(?!\b(?:in|on|at|for|under|with|among|using|during|across|within|by|to|from|of|is|are|was|were|has|had|have|the|a|an|and)\b)[\w°%.,-]+\s*){1,5}|(?:the|a|an)\s+(?:(?!\b(?:in|on|at|for|under|with|by|to|from|is|are|was|were|has|had|have|and)\b)[\w°%.-]+\s*){1,5})", re.I)

def words(text: str) -> list[str]: return [w for w in re.findall(r"[a-zµ°][a-z0-9µ°'-]*", text.lower()) if w not in STOP and len(w) > 1]
_IRREGULAR = {"rose": "rise", "risen": "rise", "fell": "fall", "fallen": "fall", "ran": "run", "kept": "keep", "lost": "lose", "took": "take", "taken": "take", "gave": "give", "made": "make", "sold": "sell", "held": "hold", "came": "come", "grew": "grow", "built": "build"}
def norm(w: str) -> str:
    w = stem(_IRREGULAR.get(w, w))
    for end in ("ing", "ed", "ly", "er"):
        if w.endswith(end) and len(w) - len(end) >= 4: w = w[:-len(end)]; break
    if len(w) > 4 and w[-1] == w[-2] and w[-1] not in "ls": w = w[:-1]
    return w[:-1] if w.endswith("e") and len(w) > 4 else w

@dataclass(frozen=True)
class Claim:
    text: str
    subject: str = ""                                         # words before the main verb
    relation: str = ""                                        # the main verb
    object: str = ""                                          # what follows it
    quantities: tuple[Quantity, ...] = ()
    scope: tuple[tuple[str, str], ...] = ()                   # (preposition, phrase)
    temporal: tuple[str, ...] = ()                            # years, versions
    stage: str = ""                                           # "old" or "new" when the wording says so
    conditions: tuple[str, ...] = ()
    evidence: tuple[str, ...] = ()
    hedged: bool = False
    negated: bool = False
    terms: frozenset[str] = field(default_factory=frozenset)  # normalised content words outside conditions
    source: str = ""                                          # provenance, for the caller

    @classmethod
    def parse(cls, text: str, source: str = "") -> "Claim":
        if not isinstance(text, str): raise TypeError(f"expected a str or a Claim, got {type(text).__name__}")
        if len(text) > MAX_CHARS: raise ValueError(f"{len(text)} characters is more than one claim (limit {MAX_CHARS})")
        t = text.strip().rstrip("."); conditions = tuple(m[0].strip(" ,") for m in CONDITION.finditer(t)); core = CONDITION.sub(" ", t).strip(" ,")
        verb = re.search(r"\b(?:is|are|was|were|has|have|had|does|do|did|can|cannot|could|will|would|may|must|should)\b(?: not\b)?(?: been\b)?|\b(?!(?:this|its|less|loss|basis|class|status|always)\b)[a-z]{3,}(?:ed|s)\b(?=\s+(?:\d|the\b|a\b|an\b|from|to|by|in|on|at|about|no\b|over|under|below|above|up|between|more|less|after|for))", core, re.I)
        s, r, o = (core[:verb.start()], verb[0], core[verb.end():]) if verb else (core, "", "")
        return cls(text, s.strip(" ,"), r, o.strip(" ,"), tuple(quantities(core)), tuple((m[1].lower(), m[2].strip(" ,")) for m in SCOPE.finditer(core)), tuple(VERSION.findall(core) + YEAR.findall(core)),
                   "new" if re.search(NEW, t, re.I) else "old" if re.search(OLD, t, re.I) else "", conditions, tuple(EVIDENCE.findall(t)), bool(HEDGE.search(core)), len(NEGATION.findall(re.split(r"[,;]| and | but ", core)[0])) % 2 == 1,
                   frozenset(norm(w) for w in words(core)) | set(names(core)), source)
