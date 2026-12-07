"""Scoring helpers of the evaluation runner (§8 citation matching, alternatives)."""
from run_eval import recall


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
