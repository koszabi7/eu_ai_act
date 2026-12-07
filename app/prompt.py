"""Prompt assembly (SPECIFICATION §7.1)."""
from __future__ import annotations

import re
from functools import lru_cache

from .config import ROOT
from .corpus import Corpus

_TAG = re.compile(r"</?\s*system_description\s*>", re.IGNORECASE)


@lru_cache(maxsize=4)
def _template(lang: str) -> str:
    return (ROOT / "prompts" / f"system_{lang}.md").read_text(encoding="utf-8")


def provisions_block(corpus: Corpus, lang: str) -> str:
    """`[<id>] <label>: <own_text>` for each citable unit, in document order."""
    lines = []
    for uid in corpus.citable_ids(lang):
        u = corpus.units[lang][uid]
        text = " ".join(u["own_text"].split())
        lines.append(f"[{uid}] {u['label']}: {text}")
    return "\n".join(lines)


def build_system(corpus: Corpus, lang: str) -> str:
    return _template(lang).replace("{{PROVISIONS}}", provisions_block(corpus, lang))


def sanitize_description(text: str) -> str:
    return _TAG.sub("", text).strip()


def build_user(description: str) -> str:
    return f"<system_description>\n{sanitize_description(description)}\n</system_description>"


def build_messages(corpus: Corpus, lang: str, description: str) -> tuple[str, str]:
    return build_system(corpus, lang), build_user(description)
