"""Robustness (criterion 5), protection (criterion 6), upload/typed validation (criterion 2).
Providers are mocked – no network."""
import io
import json

import pytest
from fastapi.testclient import TestClient

from app import assess as assess_mod
from app import providers
from app.config import settings
from app.main import app
from app.providers import LLMResult, ProviderError
from app.ratelimit import RateLimiter
from conftest import good_answer

DESC = "A recruitment tool reads applicants' CVs, ranks them and automatically rejects the lowest-ranked."


@pytest.fixture(autouse=True)
def env(monkeypatch):
    for k in ("GROQ_API_KEY", "DEEPSEEK_API_KEY", "GEMINI_API_KEY"):
        monkeypatch.setenv(k, "test-key")
    monkeypatch.setenv("PROVIDER_CHAIN", "groq,deepseek,gemini,gemini-lite")
    monkeypatch.setenv("ALLOW_PROVIDER_OVERRIDE", "0")

    async def no_sleep(_): return None
    monkeypatch.setattr(assess_mod, "_sleep", no_sleep)


def fake(monkeypatch, behaviours: dict):
    """behaviours: provider -> list of (LLMResult | ProviderError), consumed in order."""
    calls = {k: 0 for k in behaviours}
    sent = []

    def make(name):
        async def caller(client, messages, lang, timeout):
            sent.append((name, messages))
            calls[name] += 1
            item = behaviours[name][min(calls[name], len(behaviours[name])) - 1]
            if isinstance(item, Exception):
                raise item
            return item
        return caller

    for name in providers.CALLERS:
        monkeypatch.setitem(providers.CALLERS, name, make(name) if name in behaviours else make_fail(name))
    return calls, sent


def make_fail(name):
    async def caller(*a, **k):
        raise ProviderError("fatal", "not scripted")
    return caller


OK = LLMResult(good_answer(), "stop", 100, 50)


@pytest.fixture
def client():
    with TestClient(app) as c:
        app.state.limiter = RateLimiter()
        yield c


def post(client, desc=DESC, lang="en"):
    return client.post("/api/assess", json={"description": desc, "language": lang})


@pytest.mark.parametrize("failure", [
    ProviderError("retry", "HTTP 503", 503),
    ProviderError("retry", "HTTP 429", 429),
    ProviderError("retry", "timeout after 30s"),
    ProviderError("size", "HTTP 413", 413),
    LLMResult("this is not json", "stop"),
    LLMResult(good_answer(), "length"),
])
def test_fallback_when_first_provider_fails(client, monkeypatch, failure):
    calls, _ = fake(monkeypatch, {"groq": [failure, failure, failure], "deepseek": [OK]})
    r = post(client)
    assert r.status_code == 200
    body = r.json()
    assert body["meta"]["provider"] == "deepseek" and body["meta"]["fallback"] is True
    assert body["verdict"] == "HIGH_RISK"


def test_transient_error_is_retried_on_same_provider(client, monkeypatch):
    calls, _ = fake(monkeypatch, {"groq": [ProviderError("retry", "HTTP 503", 503), OK]})
    body = post(client).json()
    assert body["meta"]["provider"] == "groq" and body["meta"]["attempts"] == 2 and calls["groq"] == 2


def test_invalid_json_retry_carries_validation_error(client, monkeypatch):
    calls, sent = fake(monkeypatch, {"groq": [LLMResult("oops", "stop"), OK]})
    body = post(client).json()
    assert body["meta"]["provider"] == "groq" and body["meta"]["attempts"] == 2
    retry_msgs = sent[1][1]
    assert retry_msgs[-1]["role"] == "user" and "previous answer was invalid because" in retry_msgs[-1]["content"]


def test_all_providers_failing_gives_localised_503(client, monkeypatch):
    fake(monkeypatch, {})
    r = post(client, lang="hu", desc="Egy bank MI-modellel számítja ki a fogyasztási hitelt kérők hitelképességi pontszámát.")
    assert r.status_code == 503
    assert "MI-szolgáltatás" in r.json()["error"]["message"]
    assert r.json()["error"]["request_id"]


def test_language_selects_prompt_and_articles(client, monkeypatch):
    _, sent = fake(monkeypatch, {"groq": [LLMResult(good_answer("hu"), "stop")]})
    post(client, lang="hu", desc="Egy bank MI-modellel számítja ki a fogyasztási hitelt kérők hitelképességi pontszámát.")
    system = sent[0][1][0]["content"]
    assert "5. cikk (1) bekezdés" in system and "Article 5(1)" not in system
    assert system.startswith("Te vagy")


def test_provider_override_only_when_enabled(client, monkeypatch):
    calls, _ = fake(monkeypatch, {"groq": [OK], "deepseek": [OK]})
    client.post("/api/assess", json={"description": DESC, "language": "en", "provider": "deepseek"})
    assert calls["deepseek"] == 0 and calls["groq"] == 1
    monkeypatch.setenv("ALLOW_PROVIDER_OVERRIDE", "1")
    client.post("/api/assess", json={"description": DESC, "language": "en", "provider": "deepseek"})
    assert calls["deepseek"] == 1


def test_eleventh_request_is_rate_limited(client, monkeypatch):
    monkeypatch.setenv("RATE_GLOBAL_PER_MINUTE", "100")
    fake(monkeypatch, {"groq": [OK]})
    codes = [post(client).status_code for _ in range(11)]
    assert codes[:10] == [200] * 10 and codes[10] == 429
    r = post(client)
    assert int(r.headers["retry-after"]) > 0 and "Too many requests" in r.json()["error"]["message"]


def test_logs_never_contain_description_or_ip(client, monkeypatch, caplog):
    secret = "SECRET-PHRASE-XYZ " + DESC
    fake(monkeypatch, {"groq": [OK]})
    post(client, desc=secret)
    out = caplog.text
    assert '"request_id"' in out and '"verdict": "HIGH_RISK"' in out
    assert "SECRET-PHRASE-XYZ" not in out and "testclient" not in out and "127.0.0.1" not in out


# ---- input validation ---------------------------------------------------------------

@pytest.mark.parametrize("desc,code", [("too short", "too_short"), ("x" * 2001, "too_long"), ("   ", "empty")])
def test_typed_validation(client, desc, code):
    r = post(client, desc=desc)
    assert r.status_code == 422 and r.json()["error"]["code"] == code


def test_invalid_language(client):
    assert post(client, lang="de").json()["error"]["code"] == "invalid_language"


def upload(client, name, data, lang="en"):
    return client.post("/api/assess", data={"language": lang}, files={"file": (name, io.BytesIO(data), "text/plain")})


@pytest.mark.parametrize("name,data,code", [
    ("a.pdf", DESC.encode(), "bad_file_type"),
    ("a.txt", b"", "empty"),
    ("a.txt", b"x " * 11000, "file_too_large"),
    ("a.txt", b"\xff\xfe\x00bad" + DESC.encode(), "not_utf8"),
    ("a.txt", ("word " * 2001).encode(), "too_many_words"),
])
def test_upload_rejected_before_any_llm_call(client, monkeypatch, name, data, code):
    calls, _ = fake(monkeypatch, {"groq": [OK]})
    r = upload(client, name, data)
    assert r.status_code == 422 and r.json()["error"]["code"] == code and calls["groq"] == 0


def test_upload_equals_typed(client, monkeypatch):
    fake(monkeypatch, {"groq": [OK]})
    a = post(client).json(); b = upload(client, "t.txt", DESC.encode()).json()
    for k in ("verdict", "summary", "sections", "missing_information"):
        assert a[k] == b[k]


def test_body_limit(client):
    r = client.post("/api/assess", content=b"x" * 70000, headers={"content-type": "application/json"})
    assert r.status_code == 413


def test_provision_endpoint(client):
    assert client.get("/api/provision/art50.1?language=en").json()["label"] == "Article 50(1)"
    assert client.get("/api/provision/art6.1?language=en").status_code == 404
    assert client.get("/api/health").json()["corpus_version"] == "2026-07-27"


def test_groq_json_generation_failure_is_retried():
    import httpx
    body = '{"error":{"code":"json_validate_failed","message":"Failed to generate JSON"}}'
    err = providers._classify(400, body, httpx.Headers())
    assert err.kind == "retry"
    assert providers._classify(400, '{"error":"bad request"}', httpx.Headers()).kind == "fatal"
