# Evaluation results

All results in this table are from Groq `openai/gpt-oss-120b`.

| File | What it is | Legal text | Prompt |
|---|---|---|---|
| `ui-2026-11-12/` | 15 cases uploaded on the website, 1 run | before the 2026 amendment | first version |
| `2026-11-12-before-fix.md` | 15 cases with `run_eval.py`, 1 run | before the amendment | first version |
| `2026-11-12-subset-after.md` | T04, T05, T07, T10, T13, 3 runs | before the amendment | after the November fixes |
| `2026-11-12-after-fix-full.md` | 15 cases with `run_eval.py`, 3 runs | before the amendment | after the November fixes |
| `ui-2026-11-12-after-fix/` | 15 cases uploaded on the website, 1 run | before the amendment | after the November fixes |
| `confusion_matrix.png` | Verdicts of the two website runs, before and after the fixes | before the amendment | both |
| `2026-12-07-live.md` | 15 cases on the live site, 1 run | with the amendment | before the last prompt change of 7 December |

**Correction:** the November files say "Corpus 2026-07-27". This label was wrong, because the legal text did not yet contain the
changes of Regulation (EU) 2026/1744. The original reports were not changed.

Names: `<date>.md` is a full run of `run_eval.py`, `<date>-extra.md` is a run of the extra cases, and `<date>-reasoning.md` is the
sheet for the manual rating.
