"""Numbers in text as intervals with units, so that "250 ms", "0.25 s" and "under 300 ms" can be compared."""
from __future__ import annotations
import math, re
from dataclasses import dataclass

_U: dict[str, tuple[str, float]] = {}
def _unit(dim, factor, *names):
    for n in names: _U[n] = (dim, factor)
for f, names in ((1e-9, "ns nanosecond nanoseconds"), (1e-6, "us µs microsecond microseconds"), (1e-3, "ms millisecond milliseconds"), (1, "s sec secs second seconds"), (60, "min mins minute minutes"),
                 (3600, "h hr hrs hour hours"), (86400, "day days"), (604800, "week weeks"), (2592000, "month months"), (31536000, "year years")): _unit("time", f, *names.split())
for f, names in ((1e-9, "nm"), (1e-6, "µm um"), (1e-3, "mm"), (1e-2, "cm"), (1, "m metre metres meter meters"), (1e3, "km kilometre kilometres kilometer kilometers"), (9.4607e15, "light-year light-years light\u00a0years")): _unit("length", f, *names.split(" "))
for f, names in ((1e-6, "mg"), (1e-3, "g gram grams"), (1, "kg kilogram kilograms"), (1e3, "tonne tonnes")): _unit("mass", f, *names.split())
for f, names in ((1e-3, "ml millilitres"), (1, "l litre litres liter liters"), (1e3, "m3"), (1e-3, "cm3")): _unit("volume", f, *names.split())
for f, names in ((1, "b bytes byte"), (1e3, "kb"), (1e6, "mb"), (1e9, "gb"), (1e12, "tb"), (1024, "kib"), (1024**2, "mib"), (1024**3, "gib")): _unit("data", f, *names.split())
for f, names in ((1, "w watts"), (1e3, "kw"), (1e6, "mw"), (1e9, "gw")): _unit("power", f, *names.split())
for f, names in ((1, "pa"), (1e3, "kpa"), (1e6, "mpa"), (1e9, "gpa"), (1e5, "bar")): _unit("pressure", f, *names.split())
_unit("area", 1e4, "hectare", "hectares"); _unit("temperature", 1, "°c", "degrees celsius", "degrees"); _unit("fraction", .01, "%", "percent", "per cent"); _unit("frequency", 1, "hz")
WORDS = dict(zero=0, one=1, two=2, three=3, four=4, five=5, six=6, seven=7, eight=8, nine=9, ten=10, eleven=11, twelve=12, twenty=20, thirty=30, hundred=100)
_NAMES = "|".join(sorted(map(re.escape, _U), key=len, reverse=True)); _NUM = r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?|\b(?:" + "|".join(WORDS) + r")\b"
_UNITS = rf"(?:[ \u00a0-]?(?:{_NAMES})(?![A-Za-z0-9])(?:\s*(?:/|per )\s*(?:{_NAMES})(?![A-Za-z0-9]))?)"
_TOKEN = re.compile(rf"(?<![\w.])(?P<a>{_NUM})(?:(?:{_UNITS})?(?:\s*(?:-|–|to|and)\s*)(?P<b>{_NUM})(?={_UNITS}|(?! ?[A-Za-z%°])|\s))?(?:\s*(?P<of>/|of(?: the)?|out of)\s*(?P<n>{_NUM}))?(?P<x>\s*(?:thousand|million|billion))?(?P<u>{_UNITS})?(?P<noun>\s+[A-Za-z][A-Za-z-]+(?:\s+[A-Za-z][A-Za-z-]+)?)?", re.I)
_LOW = re.compile(r"(?:at least|no less than|not less than|more than|over|above|exceed(?:s|ed|ing)?|minimum(?: of)?|≥|>=|>)\s*$", re.I)
_HIGH = re.compile(r"(?:at most|\b(?:no|not|never)\b(?: \w+)? (?:more than|over|above|exceed\w*)|up to|under|below|less than|within|maximum(?: of)?|limit of|≤|<=|<)\s*$", re.I)
_ABOUT = re.compile(r"(?:about|around|roughly|approximately|some|nearly|almost|~|≈)\s*$", re.I)
NEAR = .05      # "about", and the largest difference that counts as mere rounding
YEAR = re.compile(rf"(?<![\w.])(?:19|20)\d\d\b(?!\.\d)(?!{_UNITS})", re.I)             # "in 1995", not "1995 mm"
_SKIP = set("of in on at to for from and or the a an is are was were per by with than as after before if when while under over that which it its more less fewer new other different".split())

@dataclass(frozen=True)
class Quantity:
    """An interval in base units. bound is True when the text gives a limit or range, not a value."""
    low: float; high: float; dim: str; noun: str = ""; bound: bool = False; text: str = ""
    def relation(self, o: "Quantity") -> str:
        """agree, conflict, unrelated, within (one is a limit, range or coarser figure that allows the other)
        or limits (two different upper limits, or two different lower ones)"""
        if self.dim != o.dim: return "unrelated"
        if self.dim in ("count", "fraction") and self.noun and o.noun and self.noun != o.noun: return "unrelated"
        low, high = max(self.low, o.low), min(self.high, o.high); noise = 1e-12 * abs(low)               # floating point
        # Limits and exact values include their ends. Rounded values do not: 1.2 and 1.3 share only the edge 1.25, and differ.
        closed = (self.bound and o.bound) or self.low == self.high or o.low == o.high
        if high - low < (-noise if closed else noise): return "conflict"
        if self.bound and o.bound:
            same_low, same_high = math.isclose(self.low, o.low), math.isclose(self.high, o.high)
            return "agree" if same_low and same_high else "limits" if (same_low and self.low == 0) or (same_high and self.high == math.inf) else "within"
        if self.bound or o.bound: return "within"
        a, b = (self.low + self.high) / 2, (o.low + o.high) / 2
        return "agree" if abs(a - b) <= NEAR * max(abs(a), abs(b)) * (1 + 1e-9) else "within"          # 91% and 91.3%; 3 s and 3.4 s

def _value(s: str) -> tuple[float, float]:
    """The number and half a unit of its last written digit."""
    s = s.lower().replace(",", ""); return float(WORDS[s] if s in WORDS else s), .5 * 10 ** -len(s.partition(".")[2])
def stem(w: str) -> str:
    w = w.lower()
    for end, new in (("ies", "y"), ("sses", "ss"), ("ches", "ch"), ("shes", "sh"), ("xes", "x"), ("s", "")):
        if w.endswith(end) and len(w) - len(end) >= 3 and not w.endswith(("ss", "us", "is")): return w[:-len(end)] + new
    return w

def quantities(text: str) -> list[Quantity]:
    out = []
    for m in _TOKEN.finditer(text):
        if max(_value(m[g])[0] for g in "abn" if m[g]) > 1e100: continue                                 # no measurement; it would overflow to infinity
        a, slack = _value(m["a"]); before, word = text[:m.start()], m["a"].lower() in WORDS
        if re.fullmatch(r"(?:19|20)\d\d", m["a"]) and not m["u"]: continue                              # a year
        if re.search(r"(?:\bv|version |release |python |sample |table |figure |§|#|-)$", before, re.I): continue   # a name
        unit = (m["u"] or "").strip(" \u00a0-").lower(); parts = [p.strip() for p in re.split(r"/|per (?!cent)", unit) if p.strip()] if unit else []
        dim, k = "count", 1.0
        if parts: dim, k = "/".join(_U[p][0] for p in parts), _U[parts[0]][1] / (_U[parts[1]][1] if len(parts) > 1 else 1)
        noun = ""
        if m["noun"]:
            for w in m["noun"].split():
                if w.lower() in _SKIP: break
                noun = stem(w); break
        if word and a == 1 and not unit: continue                                                        # "one" is usually a pronoun
        if m["x"]: k *= {"thousand": 1e3, "million": 1e6, "billion": 1e9}[m["x"].strip().lower()]
        if m["of"] and m["n"]:
            n, _ = _value(m["n"])
            if n: out.append(Quantity(a / n, a / n, "fraction", noun, text=m[0])); out.append(Quantity(n, n, "count", noun, text=m[0]))
            continue                                                                                     # "0 of 0" says nothing
        if "." not in m["a"] and (dim == "count" or (dim == "fraction" and a in (0, 100))): slack = 0.0  # counts, "0%" and "100%" are exact
        lo, hi, bound = a - slack, a + slack, False
        if m["b"] and not re.search(r"\bfrom\s*$", before, re.I): lo, hi, bound = min(a, _value(m["b"])[0]), max(a, _value(m["b"])[0]), True
        elif m["b"]: b = _value(m["b"])[0]; lo, hi = b, b                                                # "from A to B": B is the result
        elif _HIGH.search(before): lo, hi, bound = 0.0, a, True                                          # before _LOW: "no more than"
        elif _LOW.search(before): lo, hi, bound = a, math.inf, True
        elif _ABOUT.search(before): lo, hi = a - max(a * NEAR, slack), a + max(a * NEAR, slack)
        elif re.match(r"\s*(?:or more|or higher|at least)", text[m.end("u") if m["u"] else m.end("a"):]): lo, hi, bound = a, math.inf, True
        if dim == "count" and re.match(r"\s*of (?:the|its|their|these|those|all)\b", text[m.end("a"):]): dim = "part"     # "340 of the pages" is not a count of pages
        if dim == "fraction": of = re.match(r"\s*of\s+(?:the |all |its )?([A-Za-z-]+)", text[m.end("u"):]); noun = stem(of[1]) if of else ""
        out.append(Quantity(lo * k, hi * k, dim, noun, bound, m[0].strip()))
    for m in re.finditer(r"\b(?:all|every|each)\s+(?:of the\s+)?(?:\d+\s+)?([A-Za-z-]+)", text, re.I): out.append(Quantity(1, 1, "fraction", stem(m[1]), text=m[0]))
    for m in re.finditer(r"\b(?:no|zero)\s+([A-Za-z-]+)(?:\s+([A-Za-z-]+))?", text, re.I):
        if m[1].lower() not in ("longer", "more", "less"): out.append(Quantity(0, 0, "count", stem(m[2] if m[2] and m[2].lower() not in _SKIP | {"were", "was", "recorded"} else m[1]), text=m[0]))
    return out

def names(text: str) -> list[str]:
    """Numbers that name something: versions, samples, tables."""
    return [f"{m[1].lower()}-{m[2]}" for m in re.finditer(r"\b(v|version|release|python|sample|table|figure)\s?(\d+(?:\.\d+)*)\b", text, re.I)]

def compare(a: list[Quantity], b: list[Quantity]) -> tuple[str, str]:
    """Overall numeric relation of two claims, and the pair of phrases that decided it."""
    seen = {}
    for x in a:
        for y in b:
            r = x.relation(y); seen.setdefault(r, f"{x.text!r} / {y.text!r}")
    comparable_a = sum(any(x.relation(y) != "unrelated" for y in b) for x in a)
    if "conflict" in seen and ("agree" not in seen or comparable_a > 1):                                  # each number should find a partner
        unmatched = [x for x in a if not any(x.relation(y) in ("agree", "within", "limits") for y in b) and any(x.relation(y) == "conflict" for y in b)]
        if unmatched: return "conflict", seen["conflict"]
    for r in ("limits", "within", "agree"):
        if r in seen: return r, seen[r]
    return "none", ""
