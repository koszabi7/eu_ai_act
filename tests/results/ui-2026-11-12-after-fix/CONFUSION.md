# Verdict confusion matrix – after fix (ui-2026-11-12-after-fix)

Rows: expected verdict (`tests/cases.json` `expected_verdict`). Columns: verdict returned by the UI. 15 cases, one run each.

| Expected \ Actual | PROH | HIGH | TRANSP | NO_FIND | UNCLEAR | Total |
|---|---|---|---|---|---|---|
| PROH | **4** | 0 | 0 | 0 | 1 (T04) | 5 |
| HIGH | 0 | **5** | 0 | 0 | 0 | 5 |
| TRANSP | 0 | 0 | **2** | 0 | 0 | 2 |
| NO_FIND | 0 | 0 | 0 | **2** | 0 | 2 |
| UNCLEAR | 0 | 0 | 0 | 0 | **1** | 1 |
| Total | 4 | 5 | 2 | 2 | 2 | 15 |

Exact agreement 14/15 = 93%.

| Class | Precision | Recall | Support |
|---|---|---|---|
| PROHIBITED | 100% | 80% | 5 |
| HIGH_RISK | 100% | 100% | 5 |
| TRANSPARENCY_ONLY | 100% | 100% | 2 |
| NO_FINDING_IN_SCOPE | 100% | 100% | 2 |
| UNCLEAR | 50% | 100% | 1 |

Notes:

- T04 PROHIBITED → UNCLEAR in this run; 3 repeats of T04 all returned PROHIBITED (see T04.md), so with repeats the PROHIBITED row is 7/8 correct.
- Every remaining error moves towards UNCLEAR, never to a wrong definite class: the model fails safe by hedging.

![confusion matrices](../confusion_matrix.png)
