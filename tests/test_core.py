"""Assessment core and rate limiter without the web layer – no network."""
import asyncio
import json
from pathlib import Path

import pytest

from app import assess as assess_mod
from app import providers
from app.prompt import _template
from app.providers import LLMResult
from app.ratelimit import RateLimiter
from app.validation import SECTIONS, VERDICT_SUMMARY, VERDICTS, InvalidResponse, check_schema, validate_and_repair
from conftest import good_answer

CASES = [c for name in ("cases.json", "cases_extra.json")
         for c in json.loads((Path(__file__).parent / name).read_text(encoding="utf-8"))]


# ---- summary follows the shown verdict (§6.5) -----------------------------------------

@pytest.mark.parametrize("lang", ["en", "hu"])
def test_summary_is_replaced_when_verdict_is_overridden(corpus, lang):
    raw = good_answer(lang, verdict="NO_FINDING_IN_SCOPE", summary="No provision applies to this system.")
    res, rep = validate_and_repair(raw, "stop", lang, corpus)
    assert rep.verdict_overridden and res["verdict"] == "HIGH_RISK"
    assert res["summary"] == VERDICT_SUMMARY[lang]["HIGH_RISK"]


def test_summary_is_kept_when_verdict_stands(corpus):
    res, rep = validate_and_repair(good_answer(summary="Original."), "stop", "en", corpus)
    assert not rep.verdict_overridden and res["summary"] == "Original."


def test_every_verdict_has_a_summary_in_both_languages():
    assert all(set(VERDICT_SUMMARY[lang]) == VERDICTS for lang in ("en", "hu"))


# ---- correction message in the language of the call (§2, §6.2) ------------------------

@pytest.mark.parametrize("lang,start,reason", [
    ("en", "Your previous answer was invalid because", "no JSON object"),
    ("hu", "Az előző válaszod érvénytelen volt, mert", "nincs JSON-objektum"),
])
def test_retry_message_uses_the_selected_language(corpus, monkeypatch, lang, start, reason):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    sent, answers = [], [LLMResult("oops", "stop"), LLMResult(good_answer(lang), "stop")]

    async def caller(client, messages, language, timeout):
        sent.append(messages)
        return answers[len(sent) - 1]

    monkeypatch.setitem(providers.CALLERS, "groq", caller)
    res = asyncio.run(assess_mod.assess("x" * 40, lang, corpus, None, provider="groq"))
    assert res["meta"]["attempts"] == 2
    retry = sent[1][-1]["content"]
    assert retry.startswith(start) and reason in retry
    if lang == "hu":
        assert "previous answer" not in retry and "Return only" not in retry


def test_every_schema_error_has_a_hungarian_reason():
    def broken(change):
        data = json.loads(good_answer("hu"))
        change(data)
        with pytest.raises(InvalidResponse) as e:
            check_schema(data, "hu")
        assert e.value.reason("hu") and e.value.reason("hu") != e.value.reason("en")

    for key in ("language", "verdict", "summary", "sections", "missing_information"):
        broken(lambda d: d.pop(key))
        broken(lambda d: d.update({key: 5}))
    for name in SECTIONS:
        broken(lambda d: d["sections"].pop(name))
        for field in ("status", "reasoning", "citations"):
            broken(lambda d: d["sections"][name].pop(field))
        broken(lambda d: d["sections"][name].update(citations=[1]))
        broken(lambda d: d["sections"][name].update(status="applies", citations=[]))


# ---- rate limiter memory (§7.3) -------------------------------------------------------

def test_expired_clients_are_forgotten(monkeypatch):
    for name in ("RATE_GLOBAL_PER_MINUTE", "RATE_GLOBAL_PER_DAY"):
        monkeypatch.setenv(name, "100000")
    now = [0.0]
    rl = RateLimiter(clock=lambda: now[0])
    for i in range(6000):
        assert rl.check(f"c{i}").allowed
    now[0] = 601
    assert rl.check("new").allowed
    assert set(rl._per_client) == {"new"}


def test_sweep_keeps_active_clients_limited(monkeypatch):
    monkeypatch.setenv("RATE_GLOBAL_PER_MINUTE", "100000")
    now = [0.0]
    rl = RateLimiter(clock=lambda: now[0])
    now[0] = 590
    assert all(rl.check("a").allowed for _ in range(10))
    now[0] = 610                                   # sweep runs, the window of "a" is still open
    d = rl.check("a")
    assert not d.allowed and d.retry_after == 580
    now[0] = 1190
    assert rl.check("a").allowed


def test_rejected_clients_are_not_stored(monkeypatch):
    monkeypatch.setenv("RATE_GLOBAL_PER_MINUTE", "1")
    rl = RateLimiter(clock=lambda: 0.0)
    assert rl.check("a").allowed
    assert not any(rl.check(f"b{i}").allowed for i in range(50))
    assert set(rl._per_client) == {"a"}


# ---- evaluation hygiene ---------------------------------------------------------------

def test_no_test_description_appears_in_a_prompt():
    prompts = " ".join(_template(lang) for lang in ("en", "hu")).casefold()
    for case in CASES:
        assert case["description"].strip().rstrip(".").casefold() not in prompts, case["id"]


def test_case_sets_are_consistent(corpus):
    assert len({c["id"] for c in CASES}) == len(CASES)
    assert sum(c["id"].startswith("T") for c in CASES) == 15
    for case in CASES:
        assert case["expected_verdict"] in VERDICTS
        for entry in case["expected_citations"]:
            for uid in entry if isinstance(entry, list) else [entry]:
                assert corpus.units[case["language"]][uid]["citable"], (case["id"], uid)
