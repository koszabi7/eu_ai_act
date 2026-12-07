"""FastAPI application: `uvicorn app.main:app` (SPECIFICATION §7)."""
from __future__ import annotations

import asyncio
import json
import logging
import sys
import time
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from . import config
from .assess import AllProvidersFailed, assess
from .config import settings
from .corpus import Corpus
from .messages import msg
from .ratelimit import RateLimiter, client_id

STATIC_DIR = Path(__file__).parent / "static"
LANGS = ("en", "hu")

log = logging.getLogger("navigator")
if not log.handlers:
    _h = logging.StreamHandler(sys.stdout)
    _h.setFormatter(logging.Formatter("%(message)s"))
    log.addHandler(_h)
    log.setLevel(logging.INFO)
    log.propagate = False


logging.getLogger("uvicorn.access").disabled = True   # access log would print raw client IPs


def log_request(**fields) -> None:
    """One structured line per request. Never contains the description, file, name, IP or output."""
    fields = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **fields}
    log.info(json.dumps(fields, ensure_ascii=False))


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.corpus = Corpus.load(rebuild=True)          # parse at startup (§3)
    app.state.client = httpx.AsyncClient()
    app.state.limiter = RateLimiter()
    app.state.sem = asyncio.Semaphore(settings.max_concurrent)
    yield
    await app.state.client.aclose()


app = FastAPI(title="EU AI Act Navigator", lifespan=lifespan, docs_url=None, redoc_url=None,
              openapi_url=None)


# ---- body size limit (§7.3) ---------------------------------------------------------
class _TooLarge(Exception):
    pass


class BodyLimitMiddleware:
    def __init__(self, app, limit: int = config.MAX_BODY_BYTES):
        self.app, self.limit = app, limit

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        headers = dict(scope["headers"])
        try:
            declared = int(headers.get(b"content-length", b"0"))
        except ValueError:
            declared = 0
        too_large = JSONResponse({"error": {"code": "body_too_large", "message": msg("en", "body_too_large")}},
                                 status_code=413)
        if declared > self.limit:
            return await too_large(scope, receive, send)
        seen = 0

        async def limited():
            nonlocal seen
            message = await receive()
            if message["type"] == "http.request":
                seen += len(message.get("body", b""))
                if seen > self.limit:
                    raise _TooLarge()
            return message

        try:
            await self.app(scope, limited, send)
        except _TooLarge:
            await too_large(scope, receive, send)


class SecurityHeadersMiddleware:
    CSP = ("default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; "
           "font-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; "
           "form-action 'self'")

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        async def wrapped(message):
            if message["type"] == "http.response.start":
                h = message.setdefault("headers", [])
                h += [(b"content-security-policy", self.CSP.encode()),
                      (b"x-content-type-options", b"nosniff"),
                      (b"referrer-policy", b"no-referrer")]
            await send(message)

        await self.app(scope, receive, wrapped)


app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(BodyLimitMiddleware)


# ---- helpers ------------------------------------------------------------------------

class ApiError(Exception):
    def __init__(self, status: int, code: str, lang: str = "en", headers: dict | None = None, **kw):
        self.status, self.code, self.lang, self.headers, self.kw = status, code, lang, headers or {}, kw


def error_response(e: ApiError, request_id: str) -> JSONResponse:
    return JSONResponse(
        {"error": {"code": e.code, "message": msg(e.lang, e.code, **e.kw), "request_id": request_id}},
        status_code=e.status, headers={"X-Request-ID": request_id, **e.headers})


def clean_description(text: str, lang: str, *, max_chars: int | None) -> str:
    text = text.replace("\x00", "")
    text = text.strip()
    if not text:
        raise ApiError(422, "empty", lang)
    if len(text) < config.MIN_TYPED_CHARS:
        raise ApiError(422, "too_short", lang, min=config.MIN_TYPED_CHARS)
    if max_chars and len(text) > max_chars:
        raise ApiError(422, "too_long", lang, max=config.MAX_TYPED_CHARS)
    return text


async def read_request(request: Request) -> tuple[str, str, str, str | None]:
    """Return (mode, language, description, provider_override) after validation."""
    ctype = request.headers.get("content-type", "")
    provider = None
    if ctype.startswith("application/json"):
        try:
            body = await request.json()
        except _TooLarge:
            raise ApiError(413, "body_too_large")
        except ValueError:
            raise ApiError(400, "bad_request")
        if not isinstance(body, dict):
            raise ApiError(400, "bad_request")
        lang = body.get("language")
        if lang not in LANGS:
            raise ApiError(422, "invalid_language")
        desc = body.get("description")
        if not isinstance(desc, str):
            raise ApiError(422, "empty", lang)
        provider = body.get("provider")
        return "typed", lang, clean_description(desc, lang, max_chars=config.MAX_TYPED_CHARS), provider
    if ctype.startswith("multipart/form-data"):
        try:
            form = await request.form()
        except _TooLarge:
            raise ApiError(413, "body_too_large")
        except Exception:
            raise ApiError(400, "bad_request")
        lang = form.get("language")
        if lang not in LANGS:
            raise ApiError(422, "invalid_language")
        up = form.get("file")
        if up is None or not hasattr(up, "read"):
            raise ApiError(422, "empty", lang)
        if not (up.filename or "").lower().endswith(".txt"):
            raise ApiError(422, "bad_file_type", lang)
        raw = await up.read(config.MAX_UPLOAD_BYTES + 1)
        if len(raw) > config.MAX_UPLOAD_BYTES:
            raise ApiError(422, "file_too_large", lang)
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            raise ApiError(422, "not_utf8", lang)
        if len(text.split()) > config.MAX_UPLOAD_WORDS:
            raise ApiError(422, "too_many_words", lang)
        return "upload", lang, clean_description(text, lang, max_chars=None), form.get("provider")
    raise ApiError(400, "bad_request")


# ---- endpoints ----------------------------------------------------------------------

@app.post("/api/assess")
async def api_assess(request: Request):
    request_id = uuid.uuid4().hex[:12]
    t0 = time.monotonic()
    ip = request.client.host if request.client else "unknown"
    cid = client_id(ip)
    log_fields = {"request_id": request_id, "mode": None, "language": None, "input_chars": None}
    try:
        mode, lang, description, provider = await read_request(request)
        log_fields.update(mode=mode, language=lang, input_chars=len(description))
        if not (settings.allow_provider_override and provider in settings.provider_chain):
            provider = None

        decision = request.app.state.limiter.check(cid)
        if not decision.allowed:
            raise ApiError(429, "rate_limited", lang, headers={"Retry-After": str(decision.retry_after)},
                           wait=decision.retry_after)

        async with request.app.state.sem:
            try:
                result = await assess(description, lang, request.app.state.corpus,
                                      request.app.state.client, provider=provider)
            except AllProvidersFailed as e:
                log_request(**log_fields, provider=None, model=None, attempts=e.attempts,
                            latency_ms=int((time.monotonic() - t0) * 1000), verdict=None,
                            repairs=None, error="all_providers_failed")
                raise ApiError(503, "service_unavailable", lang)

        meta = result["meta"]
        log_request(**log_fields, provider=meta["provider"], model=meta["model"],
                    attempts=meta["attempts"], latency_ms=int((time.monotonic() - t0) * 1000),
                    verdict=result["verdict"],
                    repairs={"removed_ids": len(meta["repairs"]["removed_ids"]),
                             "replaced_quotes": meta["repairs"]["replaced_quotes"],
                             "verdict_overridden": meta["repairs"]["verdict_overridden"]},
                    error=None)
        result["request_id"] = request_id
        return JSONResponse(result, headers={"X-Request-ID": request_id})
    except ApiError as e:
        if e.status != 503:
            log_request(**log_fields, error=e.code, latency_ms=int((time.monotonic() - t0) * 1000))
        return error_response(e, request_id)
    except Exception as e:                                              # noqa: BLE001
        log_request(**log_fields, error=type(e).__name__,
                    latency_ms=int((time.monotonic() - t0) * 1000))
        return error_response(ApiError(500, "internal", log_fields.get("language") or "en"), request_id)


@app.get("/api/provision/{uid}")
async def api_provision(uid: str, request: Request, language: str = "en"):
    request_id = uuid.uuid4().hex[:12]
    if language not in LANGS:
        return error_response(ApiError(422, "invalid_language"), request_id)
    unit = request.app.state.corpus.get(uid, language)
    if unit is None or not unit["citable"]:
        return error_response(ApiError(404, "not_found", language), request_id)
    return {"id": uid, "label": unit["label"], "text": unit["full_text"], "language": language}


@app.get("/api/health")
async def api_health(request: Request):
    return {"status": "ok", "corpus_version": request.app.state.corpus.version}


app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
