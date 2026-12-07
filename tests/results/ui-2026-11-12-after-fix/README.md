# UI test run 2026-11-12 – after the prompt fixes (upload path)

Same 15 cases and procedure as `../ui-2026-11-12/` (before the fix): each `.txt` uploaded through `http://localhost:8000/?lang=hu&mode=upload`, description language selected per case, server restarted after the prompt change (EN prompt now ~7,200 tokens, was 6,852). Every request answered by groq (`openai/gpt-oss-120b`), no fallback. Corpus 2026-07-27. Scoring as in `tests/run_eval.py`; T10's expected citation now accepts `art6.3.a` or `art6.3.d`.

## Before → after

| Metric | Before fix | After fix |
|---|---|---|
| Verdict accuracy | 90% (13 exact) | 93% (14 exact) |
| Section accuracy | 94% | 93% |
| Citation recall | 92% | 100% |
| PASS / PARTIAL / FAIL | 12 / 2 / 1 | 14 / 0 / 1 |
| Latency median / max | 3.4 s / 6.9 s | 3.3 s / 7.2 s |

## Per case

| Case | Lang | Expected | Before | After | V | Sections | Recall | Cited IDs | Result | Change |
|---|---|---|---|---|---|---|---|---|---|---|
| [T01](T01.md) | en | PROHIBITED | PROHIBITED | PROHIBITED | 1 | 100% | 100% | art5.1.c, art5.1.c.i, annexIII.5.a | PASS | – |
| [T02](T02.md) | en | PROHIBITED | PROHIBITED | PROHIBITED | 1 | 100% | 100% | art5.1.f, annexIII.1.c, annexIII.4.b, art6.2, art50.3 | PASS | – |
| [T03](T03.md) | en | PROHIBITED | PROHIBITED | PROHIBITED | 1 | 100% | 100% | art5.1.e | PASS | – |
| [T04](T04.md) | en | PROHIBITED | PROHIBITED | UNCLEAR | 0 | 0% | 100% | art5.1.a | FAIL | **regression** |
| [T05](T05.md) | hu | PROHIBITED | PROHIBITED | PROHIBITED | 1 | 100% | 100% | art5.1.h, annexIII.1.a, art6.2, art50.1 | PASS | – |
| [T06](T06.md) | en | HIGH_RISK | HIGH_RISK | HIGH_RISK | 1 | 100% | 100% | art5.1.c, annexIII.4.a, art6.2, art50.1 | PASS | – |
| [T07](T07.md) | en | HIGH_RISK | UNCLEAR | HIGH_RISK | 1 | 100% | 100% | annexIII.3.d | PASS | fixed |
| [T08](T08.md) | en | HIGH_RISK | HIGH_RISK | HIGH_RISK | 1 | 100% | 100% | annexIII.5.b, art6.3.cont1 | PASS | – |
| [T09](T09.md) | hu | HIGH_RISK | HIGH_RISK | HIGH_RISK | 1 | 100% | 100% | art5.1.a, annexIII.5.d, art50.1 | PASS | – |
| [T10](T10.md) | en | NO_FINDING_IN_SCOPE | UNCLEAR | NO_FINDING_IN_SCOPE | 1 | 100% | 100% | annexIII.4.a, art6.3.a | PASS | fixed |
| [T11](T11.md) | en | TRANSPARENCY_ONLY | TRANSPARENCY_ONLY | TRANSPARENCY_ONLY | 1 | 100% | 100% | art50.1 | PASS | – |
| [T12](T12.md) | hu | TRANSPARENCY_ONLY | TRANSPARENCY_ONLY | TRANSPARENCY_ONLY | 1 | 100% | 100% | art5.1.a, art6.3, art50.2, art50.4 | PASS | – |
| [T13](T13.md) | en | HIGH_RISK | HIGH_RISK | HIGH_RISK | 1 | 100% | 100% | annexIII.4.a, art6.3.cont1, art50.1 | PASS | fixed |
| [T14](T14.md) | en | NO_FINDING_IN_SCOPE | NO_FINDING_IN_SCOPE | NO_FINDING_IN_SCOPE | 1 | 100% | n/a | art5.1.a, annexIII.1, art50.1 | PASS | – |
| [T15](T15.md) | hu | UNCLEAR | UNCLEAR | UNCLEAR | 1 | 100% | n/a | – | PASS | – |

## Findings

1. **Fixed:** T07 (Annex III 3(d) no longer hedged by Art. 6(3)), T13 (Art. 50(1) now applies), T10 (derogation applied from stated facts, exact verdict), T05 (no Art. 50(3) for remote identification).
2. **Regression, intermittent – T04:** first run UNCLEAR because 'significant harm' under Art. 5(1)(a) was not stated literally. Three repeats gave PROHIBITED, so 3 of 4 runs correct. Likely a side effect of the 'positive facts' wording.
3. **Art. 50(1) rule not reliable yet:** in 2 of the 3 T04 repeats the model still applied 50.1 to an app that only presents audio and images, which the new rule explicitly excludes.
4. **Citation noise increased:** T14 now cites a provision in every section although none is a close candidate; T12 cites art6.3 with no Annex III match. Consider a validation step that drops citations from `does_not_apply` sections unless the reasoning names them.
5. Rate limiter behaved as specified again (11th request in 10 minutes → HTTP 429); T09 needed one backend retry.
