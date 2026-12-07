"""Corpus parser and index (SPECIFICATION §3).

Turns the EUR-Lex markdown files into addressable units with stable dotted IDs
(`art5.1.c.i`, `annexIII.4.a`, `art6.3.cont1`) that are identical in English and Hungarian.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORPUS_DIR = ROOT / "data" / "ai-act"
INDEX_PATH = ROOT / "data" / "index.json"
LANGS = ("en", "hu")

# (file stem, document kind, id prefix)
DOCUMENTS = [
    ("art05", "article", "art5"),
    ("art06", "article", "art6"),
    ("annex03", "annex", "annexIII"),
    ("art50", "article", "art50"),
]

# ---- citability (§3.2) -------------------------------------------------------------
_CITABLE_PREFIXES = ("art5", "art6.2", "art6.3", "annexIII",
                     "art50.1", "art50.2", "art50.3", "art50.4", "art50.5")


def is_citable(uid: str) -> bool:
    if uid.endswith(".title"):
        return False
    return any(uid == p or uid.startswith(p + ".") for p in _CITABLE_PREFIXES)


# ---- marker recognition ------------------------------------------------------------
_ROMAN = {"i": 1, "ii": 2, "iii": 3, "iv": 4, "v": 5, "vi": 6, "vii": 7, "viii": 8, "ix": 9, "x": 10}

RE_PARA_EN = re.compile(r"^(\d+[a-z]?)\.\s{2,}(.*)$")     # "1.   text", "1a.   text"
RE_PARA_HU = re.compile(r"^\((\d+[a-z]?)\)\s{2,}(.*)$")   # "(1)   text", "(1a)   text"
RE_AREA = re.compile(r"^(\d+)\.\s*$")                    # annex: "1."
RE_POINT_EN = re.compile(r"^\(([a-z]+)\)\s*$")           # "(a)" or "(iii)"
RE_POINT_HU = re.compile(r"^([a-z]+)\)\s*$")             # "a)"
RE_SUB_HU = re.compile(r"^([ivx]+)\.\s*$")               # "iii."


@dataclass
class _Node:
    uid: str
    kind: str  # title | intro | para | area | point | sub | cont
    number: str = ""
    parent: "_Node | None" = None
    lines: list[str] = field(default_factory=list)
    children: list["_Node"] = field(default_factory=list)
    pending: list[str] = field(default_factory=list)  # unnumbered lines awaiting a verdict


def _marker(line: str, lang: str, kind: str):
    """Return (level, number, inline_text) if `line` is a structural marker, else None.

    EN "(i)" is always read as a roman sub-point: the corpus has no single-letter point beyond (h),
    and Art. 5(1)(h) is followed by sub-points (i)-(iii).
    """
    if kind == "article":
        m = (RE_PARA_EN if lang == "en" else RE_PARA_HU).match(line)
        if m:
            return "para", m.group(1), m.group(2).strip()
    else:
        m = RE_AREA.match(line)
        if m:
            return "area", m.group(1), ""
    if lang == "en":
        m = RE_POINT_EN.match(line)
        if m:
            tok = m.group(1)
            return ("sub" if tok in _ROMAN else "point"), tok, ""
    else:
        m = RE_SUB_HU.match(line)
        if m:
            return "sub", m.group(1), ""
        m = RE_POINT_HU.match(line)
        if m:
            return "point", m.group(1), ""
    return None


def parse_document(text: str, kind: str, prefix: str, lang: str) -> list[_Node]:
    """Parse one source file into a flat list of nodes in document order."""
    raw = [ln.rstrip() for ln in text.replace("\r\n", "\n").split("\n")]
    lines = [ln.strip() for ln in raw]
    # header: line 0 = "Article 5" / "ANNEX III", then blank, then title, then blank
    nonblank = [ln for ln in lines if ln]
    title = nonblank[1]
    body = nonblank[2:]

    nodes: list[_Node] = []
    title_node = _Node(f"{prefix}.title", "title", lines=[title])
    nodes.append(title_node)

    top: _Node | None = None       # current paragraph / area
    point: _Node | None = None     # current lettered point
    sub: _Node | None = None       # current roman sub-point
    last: _Node | None = None      # last structural node that received text
    expect_text: _Node | None = None  # marker seen on its own line; next line is its text
    cont_count: dict[str, int] = {}

    def add(node: _Node):
        nodes.append(node)
        if node.parent:
            node.parent.children.append(node)

    def resolve_pending(n: _Node | None, as_text: bool):
        """Unnumbered lines that were waiting on node n: merge into its text."""
        if n is not None and n.pending and as_text:
            n.lines.extend(n.pending)
            n.pending.clear()

    def flush_pending_as_cont(n: _Node | None):
        if n is None or not n.pending:
            return
        for ln in n.pending:
            cont_count[n.uid] = cont_count.get(n.uid, 0) + 1
            c = _Node(f"{n.uid}.cont{cont_count[n.uid]}", "cont", parent=n, lines=[ln])
            add(c)
        n.pending.clear()

    def flush_all():
        for n in (sub, point, top):
            flush_pending_as_cont(n)

    intro_done = kind == "article"

    for line in body:
        if not intro_done:
            # annex: first body line is the lead-in sentence
            add(_Node(f"{prefix}.intro", "intro", lines=[line]))
            intro_done = True
            continue

        if expect_text is not None:
            expect_text.lines.append(line)
            last = expect_text
            expect_text = None
            continue

        mk = _marker(line, lang, kind)
        if mk is not None:
            level, num, inline = mk
            # A new numbered node: pending unnumbered lines of the previous open nodes are
            # decided now. They become text of a node that is followed by deeper children
            # (e.g. Art. 6(3) "The first subparagraph shall apply where:"), else continuations.
            if level in ("para", "area"):
                flush_all()
                top = _Node(f"{prefix}.{num}", "para" if level == "para" else "area", num)
                top.lines = [inline] if inline else []
                add(top)
                point = sub = None
                last = top
                if not inline:
                    expect_text = top
            elif level == "point":
                resolve_pending(top, as_text=True)   # lines before the first point are intro text
                if sub is not None:
                    flush_pending_as_cont(sub)
                flush_pending_as_cont(point)
                point = _Node(f"{top.uid}.{num}", "point", num, parent=top)
                add(point)
                sub = None
                last = point
                expect_text = point
            else:  # sub
                resolve_pending(point, as_text=True)
                flush_pending_as_cont(sub)
                sub = _Node(f"{point.uid}.{num}", "sub", num, parent=point)
                add(sub)
                last = sub
                expect_text = sub
            continue

        # unnumbered line -------------------------------------------------------------
        if sub is not None:
            # continuation after sub-points belongs to the enclosing point (Art. 5(1)(h))
            point.pending.append(line)
            sub = None   # sub-points are closed
        elif point is not None:
            if kind == "annex":
                point.lines.append(line)            # part of the same annex point text
            else:
                top.pending.append(line)             # continuation of the paragraph (Art. 5(2))
                point = None
        elif top is not None:
            top.pending.append(line)
        else:
            raise ValueError(f"unattached line in {prefix}: {line[:60]!r}")

    # end of file
    for n in (sub, point):
        flush_pending_as_cont(n)
    flush_pending_as_cont(top)
    # pending lines left on nodes that were closed earlier are flushed on closing (see below)
    for n in nodes:
        flush_pending_as_cont(n)
    return _reorder(nodes)


def _reorder(nodes: list[_Node]) -> list[_Node]:
    """Sort into document order (continuations created late sit after their siblings)."""
    by_parent: dict[str | None, list[_Node]] = {}
    for n in nodes:
        by_parent.setdefault(n.parent.uid if n.parent else None, []).append(n)
    out: list[_Node] = []

    def walk(parent: str | None):
        for n in by_parent.get(parent, []):
            out.append(n)
            walk(n.uid)

    walk(None)
    return out


# ---- index building ----------------------------------------------------------------

def _label(uid: str, lang: str) -> str:
    """Human-readable label for an ID (§3.1)."""
    head, *rest = uid.split(".")
    en = lang == "en"
    cont = ""
    if rest and rest[-1].startswith("cont"):
        k = rest.pop()[4:]
        cont = f", continuation {k}" if en else f" ({k}. folytatás)"
    if head.startswith("annex"):
        base = "Annex III" if en else "III. melléklet"
        if not rest:
            return base + cont
        if rest[0] == "intro":
            return base + (", introductory sentence" if en else ", bevezető mondat")
        if rest[0] == "title":
            return base + (" – title" if en else " – cím")
        area, *pt = rest
        if en:
            return f"{base}, point {area}" + (f"({pt[0]})" if pt else "") + cont
        return f"{base} {area}. pont" + (f" {pt[0]}) alpont" if pt else "") + cont
    num = head[3:]
    if rest and rest[0] == "title":
        return f"Article {num} – title" if en else f"{num}. cikk – cím"
    para, *pts = rest or [None]
    if en:
        s = f"Article {num}" + (f"({para})" if para else "")
        return s + "".join(f"({p})" for p in pts) + cont
    s = f"{num}. cikk" + (f" ({para}) bekezdés" if para else "")
    if len(pts) > 0:
        s += f" {pts[0]}) pont"
    if len(pts) > 1:
        s += f" {pts[1]}. alpont"
    return s + cont


def build_index(corpus_dir: Path = CORPUS_DIR) -> dict:
    """Parse every file in both languages and return the full index structure."""
    meta = _read_source_version(corpus_dir)
    index: dict = {"corpus_version": meta, "units": {}, "order": {}}
    for lang in LANGS:
        units: dict[str, dict] = {}
        order: list[str] = []
        for stem, kind, prefix in DOCUMENTS:
            path = corpus_dir / lang / f"{stem}{lang}.md"
            nodes = parse_document(path.read_text(encoding="utf-8"), kind, prefix, lang)
            for n in nodes:
                order.append(n.uid)
                units[n.uid] = {"_node": n}
        # full text
        def full(n: _Node) -> str:
            return "\n".join(["\n".join(n.lines)] + [full(c) for c in n.children]).strip()
        for uid, d in units.items():
            n: _Node = d.pop("_node")
            d.update({
                "id": uid,
                "label": _label(uid, lang),
                "own_text": "\n".join(n.lines).strip(),
                "full_text": full(n),
                "citable": is_citable(uid),
                "parent": n.parent.uid if n.parent else None,
            })
        index["units"][lang] = units
        index["order"][lang] = order
    return index


def _read_source_version(corpus_dir: Path) -> str:
    src = (corpus_dir / "SOURCE.md").read_text(encoding="utf-8")
    m = re.search(r"state as of (\d{4}-\d{2}-\d{2})", src)
    return m.group(1) if m else "unknown"


def write_index(path: Path = INDEX_PATH) -> dict:
    idx = build_index()
    path.write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding="utf-8")
    return idx


class Corpus:
    """Loaded index used at run time."""

    def __init__(self, index: dict):
        self.version: str = index["corpus_version"]
        self.units: dict[str, dict[str, dict]] = index["units"]
        self.order: dict[str, list[str]] = index["order"]

    @classmethod
    def load(cls, rebuild: bool = True) -> "Corpus":
        if rebuild or not INDEX_PATH.exists():
            return cls(write_index())
        return cls(json.loads(INDEX_PATH.read_text(encoding="utf-8")))

    def get(self, uid: str, lang: str) -> dict | None:
        return self.units[lang].get(uid)

    def citable_ids(self, lang: str) -> list[str]:
        return [u for u in self.order[lang] if self.units[lang][u]["citable"]]
