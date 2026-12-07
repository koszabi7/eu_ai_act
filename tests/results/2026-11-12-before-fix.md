# Evaluation 2026-11-12

Corpus 2026-07-27; 15 cases × 1 run(s); each provider forced, no fallback.

## Comparison

| Provider | Verdict acc. | Section acc. | Citation recall | Invalid IDs (raw) | Bad quotes (raw) | Verdict overrides | Consistency | Median | p95 | Retry rate |
|---|---|---|---|---|---|---|---|---|---|---|
| groq | 90% | 98% | 81% | 0% | 3% | 0% | n/a | 3.2s | 4.3s | 0% |

## Per provider

### groq – `openai/gpt-oss-120b`

| Case | Lang | Expected | Got | V | Sections | Recall | Cited IDs | Repairs | Latency | Tries |
|---|---|---|---|---|---|---|---|---|---|---|
| T01#1 | en | PROHIBITED | PROHIBITED | 1 | 100% | 100% | annexIII.5.a, art5.1.c.i, art6.3.cont1 | 0 id / 0 q | 3.2s | 1 |
| T02#1 | en | PROHIBITED | PROHIBITED | 1 | 100% | 100% | annexIII.1.c, art5.1.f, art50.3, art6.2 | 0 id / 0 q | 2.1s | 1 |
| T03#1 | en | PROHIBITED | PROHIBITED | 1 | 100% | 100% | annexIII.1.a, art5.1.e, art6.2 | 0 id / 0 q | 3.0s | 1 |
| T04#1 | en | PROHIBITED | PROHIBITED | 1 | 100% | 100% | art5.1.a, art50.1 | 0 id / 0 q | 3.6s | 1 |
| T05#1 | hu | PROHIBITED | PROHIBITED | 1 | 100% | 100% | annexIII.1.a, art5.1.h, art50.3, art6.2 | 0 id / 0 q | 3.8s | 1 |
| T06#1 | en | HIGH_RISK | HIGH_RISK | 1 | 100% | 0% | art6.2, art6.3.cont1 | 0 id / 0 q | 3.7s | 1 |
| T07#1 | en | HIGH_RISK | HIGH_RISK | 1 | 100% | 100% | annexIII.3.d, art6.2, art6.3.cont1 | 0 id / 0 q | 3.5s | 1 |
| T08#1 | en | HIGH_RISK | HIGH_RISK | 1 | 100% | 100% | annexIII.5.b, art6.3.cont1 | 0 id / 0 q | 2.4s | 1 |
| T09#1 | hu | HIGH_RISK | HIGH_RISK | 1 | 100% | 0% | annexIII.5.a, art5.1.a, art50.1, art6.2 | 0 id / 1 q | 4.4s | 1 |
| T10#1 | en | NO_FINDING_IN_SCOPE | UNCLEAR | 0.5 | 100% | 100% | annexIII.4.a, art6.3.a | 0 id / 0 q | 4.3s | 1 |
| T11#1 | en | TRANSPARENCY_ONLY | TRANSPARENCY_ONLY | 1 | 100% | 100% | art50.1 | 0 id / 0 q | 2.0s | 1 |
| T12#1 | hu | TRANSPARENCY_ONLY | TRANSPARENCY_ONLY | 1 | 100% | 50% | annexIII.intro, art5.1.a, art5.1.e, art5.1.f, art5.1.h, art50.4 | 0 id / 0 q | 4.0s | 1 |
| T13#1 | en | HIGH_RISK | UNCLEAR | 0 | 67% | 100% | annexIII.4.a, art50.1 | 0 id / 0 q | 2.7s | 1 |
| T14#1 | en | NO_FINDING_IN_SCOPE | NO_FINDING_IN_SCOPE | 1 | 100% | n/a | – | 0 id / 0 q | 1.3s | 1 |
| T15#1 | hu | UNCLEAR | UNCLEAR | 1 | 100% | n/a | – | 0 id / 0 q | 1.6s | 1 |

- Verdict accuracy **90%**, section accuracy **98%**, citation recall **81%**
- Raw hallucination rates: invalid-ID 0%, non-verbatim quote 3%, verdict-override 0%; invalid items after repair: **0**
- Consistency (1×): n/a
- Latency median 3.2s, p95 4.3s; retry rate 0%; failed runs 0; prompt tokens EN 6839 / HU 12785
- Upload path: T01 → PROHIBITED (same as typed), T05 → None (DIFFERS)
