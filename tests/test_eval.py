"""Scoring helpers of the evaluation runner (§8 citation matching, alternatives)."""
from run_eval import free_stem, reasoning_sheet, recall


def res(*ids):
    return {"sections": {"prohibited": {"citations": []},
                         "high_risk": {"citations": [{"id": i} for i in ids]},
                         "transparency": {"citations": []}}}


def test_descendant_counts_ancestor_does_not():
    case = {"expected_citations": ["art5.1.c"]}
    assert recall(case, res("art5.1.c.i")) == 1.0
    assert recall(case, res("art5.1")) == 0.0


def test_alternatives_either_one_is_enough():
    case = {"expected_citations": [["art6.3.a", "art6.3.d"]]}
    assert recall(case, res("art6.3.a")) == 1.0
    assert recall(case, res("art6.3.d")) == 1.0
    assert recall(case, res("art6.3.b")) == 0.0


def test_mixed_plain_and_alternative_entries():
    case = {"expected_citations": ["annexIII.4.a", ["art6.3.a", "art6.3.d"]]}
    assert recall(case, res("annexIII.4.a", "art6.3.d")) == 1.0
    assert recall(case, res("annexIII.4.a")) == 0.5


def test_no_expected_citations_is_not_scored():
    assert recall({"expected_citations": []}, res("art5.1.a")) is None


def test_a_new_run_never_overwrites_results(tmp_path):
    assert free_stem(tmp_path, "2026-01-01") == "2026-01-01"
    (tmp_path / "2026-01-01.md").write_text("x")
    (tmp_path / "2026-01-01-2-reasoning.md").write_text("x")
    assert free_stem(tmp_path, "2026-01-01") == "2026-01-01-3"


def test_rating_sheet_has_three_ratings_per_case_for_the_first_provider():
    sec = {"status": "applies", "reasoning": "why", "citations": [{"label": "Article 5(1)(a)", "text": "law text"}]}
    one = {"verdict": "PROHIBITED", "sections": {s: sec for s in ("prohibited", "high_risk", "transparency")}}
    rows = [{"case": {"id": "T01", "description": "d"}, "run": i, "res": one} for i in range(3)]
    sheet = reasoning_sheet([{"provider": "groq", "rows": rows}, {"provider": "deepseek", "rows": rows}])
    assert sheet.count("\nRating: \n") == 3 and "law text" in sheet and "deepseek" not in sheet
