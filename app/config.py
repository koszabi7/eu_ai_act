"""Configuration from .env / environment (SPECIFICATION §7)."""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_env(path: Path = ROOT / ".env") -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip("'\""))


load_env()


def _int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


class Settings:
    """Read lazily so tests can monkeypatch the environment."""

    @property
    def provider_chain(self) -> list[str]:
        raw = os.environ.get("PROVIDER_CHAIN", "groq,deepseek,gemini,gemini-lite")
        return [p.strip() for p in raw.split(",") if p.strip()]

    def model(self, provider: str) -> str:
        defaults = {
            "groq": ("GROQ_MODEL", "openai/gpt-oss-120b"),
            "deepseek": ("DEEPSEEK_MODEL", "deepseek-v4-pro"),
            "gemini": ("GEMINI_MODEL", "gemini-flash-latest"),
            "gemini-lite": ("GEMINI_LITE_MODEL", "gemini-flash-lite-latest"),
        }
        var, default = defaults[provider]
        return os.environ.get(var, default)

    def key(self, provider: str) -> str | None:
        var = {"groq": "GROQ_API_KEY", "deepseek": "DEEPSEEK_API_KEY",
               "gemini": "GEMINI_API_KEY", "gemini-lite": "GEMINI_API_KEY"}[provider]
        return os.environ.get(var) or None

    @property
    def deepseek_thinking(self) -> bool:
        return os.environ.get("DEEPSEEK_THINKING", "off").lower() == "on"

    @property
    def groq_reasoning_effort(self) -> str:
        return os.environ.get("GROQ_REASONING_EFFORT", "medium")

    @property
    def allow_provider_override(self) -> bool:
        return os.environ.get("ALLOW_PROVIDER_OVERRIDE", "0") == "1"

    @property
    def total_budget_s(self) -> float:
        return float(os.environ.get("TOTAL_BUDGET_S", 60))

    @property
    def salt(self) -> str:
        return os.environ.get("CLIENT_HASH_SALT") or _RUNTIME_SALT

    # limits (§7.3)
    @property
    def per_client_limit(self) -> int: return _int("RATE_PER_CLIENT", 10)
    @property
    def per_client_window_s(self) -> int: return _int("RATE_PER_CLIENT_WINDOW_S", 600)
    @property
    def global_per_minute(self) -> int: return _int("RATE_GLOBAL_PER_MINUTE", 15)
    @property
    def global_per_day(self) -> int: return _int("RATE_GLOBAL_PER_DAY", 300)
    @property
    def max_concurrent(self) -> int: return _int("MAX_CONCURRENT_LLM", 2)


_RUNTIME_SALT = os.urandom(16).hex()
settings = Settings()

MAX_TYPED_CHARS = 2000
MIN_TYPED_CHARS = 30
MAX_UPLOAD_BYTES = 20 * 1024
MAX_UPLOAD_WORDS = 2000
MAX_BODY_BYTES = 64 * 1024
