"""Response validation and citation integrity (SPECIFICATION §6)."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

from .corpus import Corpus

VERDICTS = {"PROHIBITED", "HIGH_RISK", "TRANSPARENCY_ONLY", "NO_FINDING_IN_SCOPE", "UNCLEAR"}
STATUSES = {"applies", "may_apply", "does_not_apply"}
SECTIONS = ("prohibited", "high_risk", "transparency")
FIRM = {"applies", "may_apply"}

NO_CITATION_NOTE = {
    "en": "No valid citation could be verified for this finding, so it is shown as a possibility only.",
    "hu": "Ehhez a megállapításhoz nem sikerült érvényes hivatkozást igazolni, ezért csak lehetőségként szerepel.",
}


# Used instead of the model's summary when its verdict is overridden (step 5): the original
# summary explains the rejected verdict and could contradict the one shown.
VERDICT_SUMMARY = {
    "en": {
        "PROHIBITED": "At least one prohibited practice under Article 5 applies to the described system. The sections below give the details.",
        "HIGH_RISK": "The described system falls into a high-risk category of Annex III. The sections below give the details.",
        "TRANSPARENCY_ONLY": "Transparency obligations under Article 50 apply to the described system. No prohibited practice or high-risk category was found.",
        "NO_FINDING_IN_SCOPE": "None of the three areas checked applies to the described system.",
        "UNCLEAR": "The description does not allow a clear overall result. The sections below show what may apply.",
    },
    "hu": {
        "PROHIBITED": "A leírt rendszerre az 5. cikk szerinti legalább egy tiltott gyakorlat alkalmazandó. A részleteket az alábbi szakaszok tartalmazzák.",
        "HIGH_RISK": "A leírt rendszer a III. melléklet valamely nagy kockázatú kategóriájába tartozik. A részleteket az alábbi szakaszok tartalmazzák.",
        "TRANSPARENCY_ONLY": "A leírt rendszerre az 50. cikk szerinti átláthatósági kötelezettségek alkalmazandók. Tiltott gyakorlat vagy nagy kockázatú kategória nem állapítható meg.",
        "NO_FINDING_IN_SCOPE": "A vizsgált három terület egyike sem alkalmazandó a leírt rendszerre.",
        "UNCLEAR": "A leírás alapján nem adható egyértelmű összesített eredmény. Az alábbi szakaszok mutatják, mi lehet alkalmazandó.",
    },
}


class InvalidResponse(Exception):
    """Steps 1–2 failed: the answer cannot be used (triggers retry / fallback).

    Carries the reason in both languages, because it is sent back to the model and one call
    never mixes English and Hungarian (§2). `str(e)` is the English text."""

    def __init__(self, en: str, hu: str):
        super().__init__(en)
        self._reasons = {"en": en, "hu": hu}

    def reason(self, lang: str) -> str:
        return self._reasons[lang]


@dataclass
class Repairs:
    removed_ids: list[str] = field(default_factory=list)
    replaced_quotes: int = 0
    verdict_overridden: bool = False
    total_ids: int = 0          # all cited IDs in the raw answer (for the evaluation rates)
    total_quotes: int = 0       # quotes checked

    def as_meta(self) -> dict:
        return {"removed_ids": self.removed_ids, "replaced_quotes": self.replaced_quotes,
                "verdict_overridden": self.verdict_overridden,
                "total_ids": self.total_ids, "total_quotes": self.total_quotes}


# ---- 1. parse -----------------------------------------------------------------------

def parse_json(text: str, finish_reason: str | None = None) -> dict:
    if finish_reason in ("length", "MAX_TOKENS"):
        raise InvalidResponse("the answer was cut off by the token limit", "a válasz a tokenkorlát miatt félbeszakadt")
    if not text or not text.strip():
        raise InvalidResponse("the answer was empty", "a válasz üres volt")
    s = text.strip()
    fence = re.match(r"^```(?:json)?\s*(.*?)\s*```$", s, re.DOTALL | re.IGNORECASE)
    if fence:
        s = fence.group(1)
    start, end = s.find("{"), s.rfind("}")
    if start == -1 or end <= start:
        raise InvalidResponse("no JSON object found in the answer", "a válaszban nincs JSON-objektum")
    try:
        data = json.loads(s[start:end + 1])
    except json.JSONDecodeError as e:
        raise InvalidResponse(f"the answer is not valid JSON ({e.msg} at position {e.pos})",
                              f"a válasz nem érvényes JSON (hiba a(z) {e.pos}. pozícióban)") from e
    if not isinstance(data, dict):
        raise InvalidResponse("the JSON answer is not an object", "a JSON-válasz nem objektum")
    return data


# ---- 2. schema ----------------------------------------------------------------------

def check_schema(data: dict, lang: str) -> None:
    for key in ("language", "verdict", "summary", "sections", "missing_information"):
        if key not in data:
            raise InvalidResponse(f"missing key '{key}'", f"hiányzik a(z) '{key}' kulcs")
    if data["language"] != lang:
        raise InvalidResponse(f"'language' must be '{lang}' but is {data['language']!r}",
                              f"a 'language' értéke '{lang}' kell legyen, de {data['language']!r}")
    if data["verdict"] not in VERDICTS:
        raise InvalidResponse(f"invalid verdict {data['verdict']!r}",
                              f"érvénytelen 'verdict' érték: {data['verdict']!r}")
    if not isinstance(data["summary"], str):
        raise InvalidResponse("'summary' must be a string", "a 'summary' csak szöveg lehet")
    mi = data["missing_information"]
    if not isinstance(mi, list) or not all(isinstance(x, str) for x in mi):
        raise InvalidResponse("'missing_information' must be a list of strings",
                              "a 'missing_information' csak szövegek listája lehet")
    secs = data["sections"]
    if not isinstance(secs, dict):
        raise InvalidResponse("'sections' must be an object", "a 'sections' csak objektum lehet")
    for name in SECTIONS:
        sec = secs.get(name)
        if not isinstance(sec, dict):
            raise InvalidResponse(f"missing section '{name}'", f"hiányzik a(z) '{name}' szakasz")
        if sec.get("status") not in STATUSES:
            raise InvalidResponse(f"section '{name}' has an invalid status {sec.get('status')!r}",
                                  f"a(z) '{name}' szakasz 'status' értéke érvénytelen: {sec.get('status')!r}")
        if not isinstance(sec.get("reasoning"), str):
            raise InvalidResponse(f"section '{name}' needs a string 'reasoning'",
                                  f"a(z) '{name}' szakaszban a 'reasoning' csak szöveg lehet")
        cits = sec.get("citations")
        if not isinstance(cits, list):
            raise InvalidResponse(f"section '{name}' needs a 'citations' list",
                                  f"a(z) '{name}' szakaszból hiányzik a 'citations' lista")
        for c in cits:
            if not isinstance(c, dict) or not isinstance(c.get("id"), str) or not isinstance(c.get("quote", ""), str):
                raise InvalidResponse(f"section '{name}' has a malformed citation",
                                      f"a(z) '{name}' szakaszban hibás formátumú hivatkozás van")
        if sec["status"] in FIRM and not cits:
            raise InvalidResponse(f"section '{name}' is '{sec['status']}' but has no citation",
                                  f"a(z) '{name}' szakasz státusza '{sec['status']}', de nincs benne hivatkozás")


# ---- 4. quote normalisation ---------------------------------------------------------
_QUOTES = str.maketrans({"‘": "'", "’": "'", "‚": "'", "‛": "'", "„": '"', "“": '"', "”": '"',
                         "‟": '"', "«": '"', "»": '"'})
_DASHES = str.maketrans({"–": "-", "—": "-", "−": "-", "‐": "-", "‑": "-"})


def normalise(text: str) -> str:
    t = text.translate(_QUOTES).translate(_DASHES)
    t = re.sub(r"\s+", " ", t).strip()
    return t.rstrip(".").rstrip()


def quote_is_verbatim(quote: str, full_text: str) -> bool:
    q = normalise(quote)
    return bool(q) and q in normalise(full_text)


# ---- 5. verdict ---------------------------------------------------------------------

def derive_verdict(statuses: dict[str, str]) -> str:
    p, h, t = (statuses[s] for s in SECTIONS)
    if p == "applies":
        return "PROHIBITED"
    if h == "applies":
        return "HIGH_RISK"
    if t == "applies":
        return "TRANSPARENCY_ONLY" if p == "does_not_apply" and h == "does_not_apply" else "UNCLEAR"
    if "may_apply" in (p, h, t):
        return "UNCLEAR"
    return "NO_FINDING_IN_SCOPE"


def reconcile_verdict(model_verdict: str, statuses: dict[str, str], missing: list[str]) -> str:
    derived = derive_verdict(statuses)
    if derived != "NO_FINDING_IN_SCOPE":
        return derived
    # all three areas "does_not_apply": the model's UNCLEAR stands only for a vague input,
    # i.e. when it also lists what is missing (T15)
    if model_verdict == "UNCLEAR" and missing:
        return "UNCLEAR"
    return derived


# ---- full pipeline ------------------------------------------------------------------

def validate_and_repair(text: str, finish_reason: str | None, lang: str,
                        corpus: Corpus) -> tuple[dict, Repairs]:
    data = parse_json(text, finish_reason)
    check_schema(data, lang)
    repairs = Repairs()
    units = corpus.units[lang]
    out_sections: dict[str, dict] = {}

    for name in SECTIONS:
        sec = data["sections"][name]
        status = sec["status"]
        reasoning = sec["reasoning"].strip()
        good: list[dict] = []
        seen: set[str] = set()
        for c in sec["citations"]:
            uid = c["id"].strip()
            repairs.total_ids += 1
            unit = units.get(uid)
            if unit is None or not unit["citable"]:                     # step 3
                repairs.removed_ids.append(uid)
                continue
            if uid in seen:
                continue
            seen.add(uid)
            repairs.total_quotes += 1
            quote = c.get("quote", "")
            full = unit["full_text"]
            if quote_is_verbatim(quote, full):                          # step 4
                verified = quote.strip() if quote.strip() in full else None
            else:
                repairs.replaced_quotes += 1
                verified = None
            good.append({"id": uid, "label": unit["label"], "text": full, "quote": verified})
        if status in FIRM and not good:                                 # step 3, downgrade
            status = "may_apply"
            reasoning = f"{reasoning} {NO_CITATION_NOTE[lang]}".strip()
        out_sections[name] = {"status": status, "reasoning": reasoning, "citations": good}

    statuses = {n: out_sections[n]["status"] for n in SECTIONS}
    missing = [m.strip() for m in data["missing_information"] if m.strip()]
    verdict = reconcile_verdict(data["verdict"], statuses, missing)
    summary = data["summary"].strip()
    if verdict != data["verdict"]:
        repairs.verdict_overridden = True
        summary = VERDICT_SUMMARY[lang][verdict]

    return {
        "language": lang,
        "verdict": verdict,
        "summary": summary,
        "sections": out_sections,
        "missing_information": missing,
    }, repairs
