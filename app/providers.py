"""LLM provider clients (SPECIFICATION §7.2). All return the same `LLMResult`."""
from __future__ import annotations

import re
from dataclasses import dataclass

import httpx

from .config import settings

USER_AGENT = "eu-ai-act-navigator/1.0"
MAX_OUTPUT_TOKENS = 4000
TEMPERATURE = 0.1


@dataclass
class LLMResult:
    text: str
    finish_reason: str | None
    prompt_tokens: int | None = None
    completion_tokens: int | None = None


class ProviderError(Exception):
    """kind: 'retry' (429/5xx/timeout – retry on same provider), 'size' (413 / token limit –
    straight to the next provider), 'fatal' (auth, bad request – next provider)."""

    def __init__(self, kind: str, message: str, status: int | None = None,
                 retry_after: float | None = None):
        super().__init__(message)
        self.kind = kind
        self.status = status
        self.retry_after = retry_after


def _classify(status: int, body: str, headers: httpx.Headers) -> ProviderError:
    retry_after = None
    try:
        retry_after = float(headers.get("retry-after", ""))
    except ValueError:
        pass
    snippet = re.sub(r"\s+", " ", body)[:200]
    low = body.lower()
    if status == 413 or (status == 429 and "token" in low and ("per minute" in low or "limit" in low
                                                              or "tpm" in low or "too large" in low)):
        return ProviderError("size", f"HTTP {status}: {snippet}", status, retry_after)
    if status == 400 and "json_validate_failed" in low:
        # Groq JSON mode: the model produced unparseable JSON for this request; a retry usually works
        return ProviderError("retry", f"HTTP 400: JSON generation failed", status, retry_after)
    if status == 429 or status >= 500 or status == 408:
        return ProviderError("retry", f"HTTP {status}: {snippet}", status, retry_after)
    return ProviderError("fatal", f"HTTP {status}: {snippet}", status)


async def _post(client: httpx.AsyncClient, url: str, headers: dict, payload: dict,
                timeout: float) -> dict:
    try:
        r = await client.post(url, json=payload, headers={"User-Agent": USER_AGENT, **headers},
                              timeout=timeout)
    except httpx.TimeoutException as e:
        raise ProviderError("retry", f"timeout after {timeout:.0f}s") from e
    except httpx.HTTPError as e:
        raise ProviderError("retry", f"network error: {type(e).__name__}") from e
    if r.status_code != 200:
        raise _classify(r.status_code, r.text, r.headers)
    try:
        return r.json()
    except ValueError as e:
        raise ProviderError("retry", "provider returned non-JSON body") from e


# ---- OpenAI-compatible (Groq, DeepSeek) ---------------------------------------------

async def _openai_compatible(client, url: str, key: str, model: str, messages: list[dict],
                             timeout: float, extra: dict) -> LLMResult:
    payload = {"model": model, "messages": messages, "temperature": TEMPERATURE,
               "response_format": {"type": "json_object"}, **extra}
    data = await _post(client, url, {"Authorization": f"Bearer {key}"}, payload, timeout)
    try:
        choice = data["choices"][0]
        usage = data.get("usage") or {}
        return LLMResult(choice["message"].get("content") or "", choice.get("finish_reason"),
                         usage.get("prompt_tokens"), usage.get("completion_tokens"))
    except (KeyError, IndexError, TypeError) as e:
        raise ProviderError("retry", "unexpected response shape") from e


async def call_groq(client, messages, lang, timeout) -> LLMResult:
    return await _openai_compatible(
        client, "https://api.groq.com/openai/v1/chat/completions", settings.key("groq"),
        settings.model("groq"), messages, timeout,
        {"max_completion_tokens": MAX_OUTPUT_TOKENS,
         "reasoning_effort": settings.groq_reasoning_effort})


async def call_deepseek(client, messages, lang, timeout) -> LLMResult:
    extra = {"max_tokens": MAX_OUTPUT_TOKENS}
    if not settings.deepseek_thinking:
        extra["thinking"] = {"type": "disabled"}
    return await _openai_compatible(
        client, "https://api.deepseek.com/chat/completions", settings.key("deepseek"),
        settings.model("deepseek"), messages, timeout, extra)


# ---- Gemini -------------------------------------------------------------------------

async def _gemini(client, provider: str, messages, timeout) -> LLMResult:
    model = settings.model(provider)
    system = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
    contents = [{"role": "model" if m["role"] == "assistant" else "user",
                 "parts": [{"text": m["content"]}]} for m in messages if m["role"] != "system"]
    payload = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": contents,
        "generationConfig": {"temperature": TEMPERATURE, "responseMimeType": "application/json",
                             "maxOutputTokens": 8000},
    }
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    data = await _post(client, url, {"x-goog-api-key": settings.key(provider)}, payload, timeout)
    try:
        cand = data["candidates"][0]
        text = "".join(p.get("text", "") for p in cand.get("content", {}).get("parts", [])
                       if not p.get("thought"))
        usage = data.get("usageMetadata") or {}
        return LLMResult(text, cand.get("finishReason"), usage.get("promptTokenCount"),
                         usage.get("candidatesTokenCount"))
    except (KeyError, IndexError, TypeError) as e:
        raise ProviderError("retry", "unexpected response shape (blocked or empty)") from e


async def call_gemini(client, messages, lang, timeout) -> LLMResult:
    return await _gemini(client, "gemini", messages, timeout)


async def call_gemini_lite(client, messages, lang, timeout) -> LLMResult:
    return await _gemini(client, "gemini-lite", messages, timeout)


CALLERS = {"groq": call_groq, "deepseek": call_deepseek,
           "gemini": call_gemini, "gemini-lite": call_gemini_lite}


def attempt_timeout(provider: str, lang: str) -> float:
    return 45.0 if (provider == "deepseek" and lang == "hu") else 30.0
