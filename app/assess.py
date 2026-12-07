"""Assessment orchestration: prompt → provider chain with retries → validation (§6, §7)."""
from __future__ import annotations

import asyncio
import time

import httpx

from . import providers
from .config import settings
from .corpus import Corpus
from .prompt import build_messages
from .validation import InvalidResponse, validate_and_repair

BACKOFF = (1.0, 3.0)
MAX_RETRY_AFTER = 10.0
ATTEMPTS_PER_PROVIDER = 2

# correction request after an invalid answer, in the language of the call (§2, §6.2)
RETRY_MESSAGE = {
    "en": "Your previous answer was invalid because {reason}. Return only the corrected JSON object.",
    "hu": "Az előző válaszod érvénytelen volt, mert {reason}. Csak a javított JSON-objektumot add vissza.",
}


class AllProvidersFailed(Exception):
    def __init__(self, errors: list[str], attempts: int):
        super().__init__("; ".join(errors))
        self.errors = errors
        self.attempts = attempts


async def _sleep(seconds: float) -> None:      # separate function so tests can patch it
    await asyncio.sleep(seconds)


async def assess(description: str, lang: str, corpus: Corpus, client: httpx.AsyncClient,
                 provider: str | None = None, chain: list[str] | None = None) -> dict:
    """Run one assessment. `provider` forces a single provider without fallback."""
    t0 = time.monotonic()
    deadline = t0 + settings.total_budget_s
    system, user = build_messages(corpus, lang, description)
    base_messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]

    chain = [provider] if provider else (chain or settings.provider_chain)
    primary = (settings.provider_chain or [None])[0]
    errors: list[str] = []
    attempts = 0

    for name in chain:
        if not settings.key(name):
            errors.append(f"{name}: no API key configured")
            continue
        caller = providers.CALLERS[name]
        messages = list(base_messages)
        invalid_retry_used = False
        http_failures = 0
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 1:
                errors.append(f"{name}: time budget exhausted")
                break
            attempts += 1
            try:
                res = await caller(client, messages, lang,
                                   min(providers.attempt_timeout(name, lang), remaining))
            except providers.ProviderError as e:
                errors.append(f"{name}: {e}")
                http_failures += 1
                if e.kind != "retry" or http_failures >= ATTEMPTS_PER_PROVIDER:
                    break
                wait = BACKOFF[min(http_failures - 1, len(BACKOFF) - 1)]
                if e.retry_after is not None:
                    if e.retry_after > MAX_RETRY_AFTER:
                        break
                    wait = e.retry_after
                if time.monotonic() + wait >= deadline:
                    break
                await _sleep(wait)
                continue

            try:
                result, repairs = validate_and_repair(res.text, res.finish_reason, lang, corpus)
            except InvalidResponse as e:
                errors.append(f"{name}: invalid answer ({e})")
                if invalid_retry_used:
                    break
                invalid_retry_used = True
                messages = base_messages + [
                    {"role": "assistant", "content": res.text or "{}"},
                    {"role": "user", "content": RETRY_MESSAGE[lang].format(reason=e.reason(lang))},
                ]
                continue

            result["meta"] = {
                "provider": name,
                "model": settings.model(name),
                "attempts": attempts,
                "latency_ms": int((time.monotonic() - t0) * 1000),
                "corpus_version": corpus.version,
                "fallback": bool(primary and name != primary and provider is None),
                "prompt_tokens": res.prompt_tokens,
                "completion_tokens": res.completion_tokens,
                "repairs": repairs.as_meta(),
            }
            return result

    raise AllProvidersFailed(errors, attempts)
