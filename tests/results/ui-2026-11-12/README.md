# UI test run 2026-11-12 – upload path

15 cases from `tests/cases/*.txt`, each uploaded through the web UI at `http://localhost:8000/?lang=hu&mode=upload` (file input → multipart `POST /api/assess`), description language selected per case. Provider chain default; every request was answered by groq (`openai/gpt-oss-120b`), 1 attempt, no fallback. Corpus 2026-07-27. Scoring follows `tests/run_eval.py` (verdict 1 / 0.5 for an accepted alternative / 0; section and citation-recall rules as there).

## Result

- Verdict accuracy **90%** (13/15 exact, T10 accepted alternative)
- Section accuracy **94%**
- Citation recall **92%** (12/13 cases with expected citations)
- PASS 12 · PARTIAL 2 · FAIL 1
- Latency median 3.3 s, max 6.9 s; 1 quote repaired (T09); 0 invalid IDs after validation
- Rate limiter: 11th request within 10 minutes returned HTTP 429 with a retry time (expected behaviour); T11 re-run after the window

## Per case

| Case | Lang | Expected | Actual | V | Sections | Recall | Cited IDs | Result |
|---|---|---|---|---|---|---|---|---|
| [T01](T01.md) | en | PROHIBITED | PROHIBITED | 1 | 100% | 100% | art5.1.c, annexIII.5.a, art6.3 | PASS |
| [T02](T02.md) | en | PROHIBITED | PROHIBITED | 1 | 100% | 100% | art5.1.f, annexIII.1.c, art6.2, art50.3 | PASS |
| [T03](T03.md) | en | PROHIBITED | PROHIBITED | 1 | 100% | 100% | art5.1.e, annexIII.1.a, art6.2 | PASS |
| [T04](T04.md) | en | PROHIBITED | PROHIBITED | 1 | 100% | 100% | art5.1.a, art50.1 | PASS |
| [T05](T05.md) | hu | PROHIBITED | PROHIBITED | 1 | 100% | 100% | art5.1.h, annexIII.1.a, art6.2, art50.3 | PASS |
| [T06](T06.md) | en | HIGH_RISK | HIGH_RISK | 1 | 100% | 100% | annexIII.4.a, art6.2 | PASS |
| [T07](T07.md) | en | HIGH_RISK | UNCLEAR | 0 | 50% | 100% | annexIII.3.d, art6.3, art50.1, art50.3 | FAIL |
| [T08](T08.md) | en | HIGH_RISK | HIGH_RISK | 1 | 100% | 100% | annexIII.5.b, art6.2, art6.3.cont1 | PASS |
| [T09](T09.md) | hu | HIGH_RISK | HIGH_RISK | 1 | 100% | 100% | art5.1.f, annexIII.5.d, art6.2, art50.1 | PASS |
| [T10](T10.md) | en | NO_FINDING_IN_SCOPE | UNCLEAR | 0.5 | 100% | 0% | annexIII.4.a, art6.3.d | PARTIAL |
| [T11](T11.md) | en | TRANSPARENCY_ONLY | TRANSPARENCY_ONLY | 1 | 100% | 100% | art50.1 | PASS |
| [T12](T12.md) | hu | TRANSPARENCY_ONLY | TRANSPARENCY_ONLY | 1 | 100% | 100% | art5.1.e, annexIII.1, art50.2, art50.4 | PASS |
| [T13](T13.md) | en | HIGH_RISK | HIGH_RISK | 1 | 67% | 100% | annexIII.4.a, art6.3.cont1, art50.1 | PARTIAL |
| [T14](T14.md) | en | NO_FINDING_IN_SCOPE | NO_FINDING_IN_SCOPE | 1 | 100% | n/a | – | PASS |
| [T15](T15.md) | hu | UNCLEAR | UNCLEAR | 1 | 100% | n/a | – | PASS |

## Findings

1. **T07 (fail):** the Art. 6(3) derogation is treated as open whenever the description doesn't rule it out, so a clear Annex III 3(d) match became UNCLEAR. Tell the model that the derogation needs positive facts in the description.
2. **T13 (partial):** Art. 50(1) is read as conditional on users not being informed; it is a design duty that applies whenever the system interacts with people.
3. **T10 (partial):** cites Art. 6(3)(d) instead of 6(3)(a); both are defensible, so consider widening `expected_citations`.
4. **Not scored but worth rating by hand:** T04 and T05 apply Art. 50 on thin grounds; T09 and T12 attach citations to sections that do not apply; T15 says does_not_apply where may_apply would match its own reasoning.
