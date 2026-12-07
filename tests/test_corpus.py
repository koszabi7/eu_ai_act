"""Parser guarantees (SPECIFICATION §3.3) – no network."""
import json
import re
from pathlib import Path

from app.corpus import CORPUS_DIR, DOCUMENTS, LANGS, build_index, is_citable

EXPECTED = json.loads((Path(__file__).parent / "expected_ids.json").read_text())


def test_ids_match_expected_exactly(corpus):
    for lang in LANGS:
        assert corpus.order[lang] == EXPECTED["ids"], lang


def test_en_hu_identical_ids_and_citable_flags(corpus):
    en, hu = corpus.units["en"], corpus.units["hu"]
    assert set(en) == set(hu)
    assert {k: v["citable"] for k, v in en.items()} == {k: v["citable"] for k, v in hu.items()}


def test_citable_set_follows_spec(corpus):
    citable = {u for u, d in corpus.units["en"].items() if d["citable"]}
    assert citable == set(EXPECTED["citable"])
    for uid in ("art6.1", "art6.1.a", "art6.4", "art6.8", "art50.6", "art50.7", "art5.title"):
        assert uid not in citable
    for uid in ("art5.1.h.cont1", "art6.2", "art6.3.cont1", "art50.4.cont1", "annexIII.intro", "annexIII.8.b"):
        assert uid in citable
    assert not is_citable("art50.60") and not is_citable("art5x.1")


def test_no_empty_units_and_full_text_contains_children(corpus):
    for lang in LANGS:
        for uid, u in corpus.units[lang].items():
            assert u["own_text"].strip(), (lang, uid)
            assert u["full_text"].strip(), (lang, uid)
            assert u["label"], (lang, uid)
            if u["parent"]:
                assert u["own_text"] in corpus.units[lang][u["parent"]]["full_text"]


def _words(s):
    return re.sub(r"\s+", " ", s).strip()


def test_leaves_reproduce_source_text():
    """Concatenated own texts == source body without structural markers (nothing lost/duplicated)."""
    idx = build_index()
    marker = re.compile(r"^(?:\(?\d+\)?\.?|\(?[a-z]{1,4}[\).])\s*$")
    for lang in LANGS:
        for stem, kind, prefix in DOCUMENTS:
            src = (CORPUS_DIR / lang / f"{stem}{lang}.md").read_text(encoding="utf-8").split("\n")
            body = [l.strip() for l in src if l.strip()][1:]           # drop "Article 5" header
            body = [l for l in body if not marker.match(l)]
            body = [re.sub(r"^(\(\d+[a-z]?\)|\d+[a-z]?\.)\s{2,}", "", l) for l in body]
            parts = [idx["units"][lang][u]["own_text"] for u in idx["order"][lang]
                     if u == f"{prefix}.title" or u.startswith(prefix + ".")]
            assert _words(" ".join(parts)) == _words(" ".join(body)), (lang, prefix)


def test_labels_both_languages(corpus):
    assert corpus.units["en"]["art5.1.f"]["label"] == "Article 5(1)(f)"
    assert corpus.units["hu"]["art5.1.f"]["label"] == "5. cikk (1) bekezdés f) pont"
    assert corpus.units["en"]["annexIII.4.a"]["label"] == "Annex III, point 4(a)"
    assert corpus.units["hu"]["annexIII.4.a"]["label"] == "III. melléklet 4. pont a) alpont"


def test_art6_3_structure(corpus):
    en = corpus.units["en"]
    assert "The first subparagraph shall apply" in en["art6.3"]["own_text"]
    assert en["art6.3.cont1"]["own_text"].startswith("Notwithstanding the first subparagraph")
    assert "profiling" in en["art6.3"]["full_text"]


def test_2026_amendment_is_in_the_corpus(corpus):
    """Points and paragraphs inserted by Regulation (EU) 2026/1744."""
    en, hu = corpus.units["en"], corpus.units["hu"]
    for uid in ("art5.1.ba", "art5.1.bb", "art5.1a", "art5.1a.a.ii", "art5.1a.b", "art5.1b"):
        assert en[uid]["citable"] and hu[uid]["citable"], uid
    for uid in ("art6.1a", "art6.1b", "art6.1c"):
        assert not en[uid]["citable"] and not hu[uid]["citable"], uid
    assert en["art5.1.ba"]["label"] == "Article 5(1)(ba)"
    assert hu["art5.1.ba"]["label"] == "5. cikk (1) bekezdés ba) pont"
    assert en["art5.1a.a.i"]["label"] == "Article 5(1a)(a)(i)"
    assert hu["art5.1a.a.i"]["label"] == "5. cikk (1a) bekezdés a) pont i. alpont"
    assert "explicit consent" in en["art5.1.ba"]["own_text"]
    assert "The Commission shall encourage" in en["art50.7"]["own_text"]
