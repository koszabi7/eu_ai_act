# Verdict confusion matrix – before fix (ui-2026-11-12)

Rows: expected verdict (`tests/cases.json` `expected_verdict`). Columns: verdict returned by the UI. 15 cases, one run each.

| Expected \ Actual | PROH | HIGH | TRANSP | NO_FIND | UNCLEAR | Total |
|---|---|---|---|---|---|---|
| PROH | **5** | 0 | 0 | 0 | 0 | 5 |
| HIGH | 0 | **4** | 0 | 0 | 1 (T07) | 5 |
| TRANSP | 0 | 0 | **2** | 0 | 0 | 2 |
| NO_FIND | 0 | 0 | 0 | **1** | 1 (T10) | 2 |
| UNCLEAR | 0 | 0 | 0 | 0 | **1** | 1 |
| Total | 5 | 4 | 2 | 1 | 3 | 15 |

Exact agreement 13/15 = 87%.

| Class | Precision | Recall | Support |
|---|---|---|---|
| PROHIBITED | 100% | 100% | 5 |
| HIGH_RISK | 100% | 80% | 5 |
| TRANSPARENCY_ONLY | 100% | 100% | 2 |
| NO_FINDING_IN_SCOPE | 100% | 50% | 2 |
| UNCLEAR | 33% | 100% | 1 |

Notes:

- T10 expected NO_FINDING_IN_SCOPE, got UNCLEAR, which `cases.json` accepts as an alternative (verdict score 0.5); it is still counted off-diagonal here.
- T07 HIGH_RISK → UNCLEAR: Art. 6(3) derogation treated as open.

![confusion matrices](../confusion_matrix.png)
