# Evaluation 2026-11-12

Corpus 2026-07-27; 15 cases × 3 run(s); each provider forced, no fallback.

## Comparison

| Provider | Verdict acc. | Section acc. | Citation recall | Invalid IDs (raw) | Bad quotes (raw) | Verdict overrides | Consistency | Median | p95 | Retry rate |
|---|---|---|---|---|---|---|---|---|---|---|
| groq | 96% | 97% | 97% | 0% | 3% | 0% | 87% | 3.1s | 6.0s | 4% |

## Per provider

### groq – `openai/gpt-oss-120b`

| Case | Lang | Expected | Got | V | Sections | Recall | Cited IDs | Repairs | Latency | Tries |
|---|---|---|---|---|---|---|---|---|---|---|
| T01#1 | en | PROHIBITED | PROHIBITED | 1 | 100% | 100% | annexIII.5.a, art5.1.c, art5.1.c.i, art6.3.cont1 | 0 id / 0 q | 3.7s | 1 |
| T01#2 | en | PROHIBITED | PROHIBITED | 1 | 100% | 100% | annexIII.5.a, art5.1.c.i | 0 id / 0 q | 2.6s | 1 |
| T01#3 | en | PROHIBITED | PROHIBITED | 1 | 100% | 100% | annexIII.5.a, art5.1.c, art5.1.c.i | 0 id / 0 q | 2.5s | 1 |
| T02#1 | en | PROHIBITED | PROHIBITED | 1 | 100% | 100% | annexIII.1.c, art5.1.f, art50.3, art6.2 | 0 id / 0 q | 3.2s | 1 |
| T02#2 | en | PROHIBITED | PROHIBITED | 1 | 100% | 100% | annexIII.1.c, art5.1.f, art50.3, art6.2 | 0 id / 1 q | 3.9s | 1 |
| T02#3 | en | PROHIBITED | PROHIBITED | 1 | 100% | 100% | annexIII.1.c, art5.1.f, art50.3, art6.2 | 0 id / 0 q | 2.9s | 1 |
| T03#1 | en | PROHIBITED | PROHIBITED | 1 | 100% | 100% | art5.1.e | 0 id / 0 q | 2.2s | 1 |
| T03#2 | en | PROHIBITED | PROHIBITED | 1 | 100% | 100% | annexIII.1.a, art5.1.e, art50.1 | 0 id / 0 q | 2.5s | 1 |
| T03#3 | en | PROHIBITED | PROHIBITED | 1 | 100% | 100% | art5.1.e | 0 id / 0 q | 2.7s | 1 |
| T04#1 | en | PROHIBITED | UNCLEAR | 0 | 0% | 100% | art5.1.a, art50.1 | 0 id / 0 q | 3.5s | 1 |
| T04#2 | en | PROHIBITED | PROHIBITED | 1 | 100% | 100% | art5.1.a | 0 id / 0 q | 3.1s | 1 |
| T04#3 | en | PROHIBITED | PROHIBITED | 1 | 100% | 100% | art5.1.a | 0 id / 0 q | 2.1s | 1 |
| T05#1 | hu | PROHIBITED | PROHIBITED | 1 | 100% | 100% | annexIII.1.a, art5.1.h, art50.3 | 0 id / 0 q | 4.2s | 1 |
| T05#2 | hu | PROHIBITED | PROHIBITED | 1 | 100% | 100% | annexIII.1.a, art5.1.h, art50.1, art6.2 | 0 id / 0 q | 4.2s | 1 |
| T05#3 | hu | PROHIBITED | PROHIBITED | 1 | 100% | 100% | annexIII.1.a, art5.1.h, art50.1 | 0 id / 0 q | 5.1s | 1 |
| T06#1 | en | HIGH_RISK | HIGH_RISK | 1 | 100% | 100% | annexIII.4.a, art5.1.c, art50.1 | 0 id / 0 q | 3.7s | 1 |
| T06#2 | en | HIGH_RISK | HIGH_RISK | 1 | 100% | 100% | annexIII.4.a, art6.3.cont1 | 0 id / 0 q | 2.4s | 1 |
| T06#3 | en | HIGH_RISK | HIGH_RISK | 1 | 100% | 100% | annexIII.4.a, art5.1.c, art50.1 | 0 id / 0 q | 8.1s | 2 |
| T07#1 | en | HIGH_RISK | HIGH_RISK | 1 | 100% | 100% | annexIII.3.d, art5.1.f, art50.1, art6.2 | 0 id / 0 q | 3.6s | 1 |
| T07#2 | en | HIGH_RISK | HIGH_RISK | 1 | 100% | 100% | annexIII.3.d | 0 id / 0 q | 2.9s | 1 |
| T07#3 | en | HIGH_RISK | HIGH_RISK | 1 | 100% | 100% | annexIII.3.d, art6.2 | 0 id / 0 q | 3.5s | 1 |
| T08#1 | en | HIGH_RISK | HIGH_RISK | 1 | 100% | 100% | annexIII.5.b, art6.3.cont1 | 0 id / 0 q | 2.9s | 1 |
| T08#2 | en | HIGH_RISK | HIGH_RISK | 1 | 100% | 100% | annexIII.5.b, art6.2 | 0 id / 0 q | 2.7s | 1 |
| T08#3 | en | HIGH_RISK | HIGH_RISK | 1 | 100% | 100% | annexIII.5.b, art6.3.cont1 | 0 id / 0 q | 2.6s | 1 |
| T09#1 | hu | HIGH_RISK | HIGH_RISK | 1 | 100% | 100% | annexIII.5.d, art5.1.a, art50.1 | 0 id / 0 q | 5.0s | 1 |
| T09#2 | hu | HIGH_RISK | HIGH_RISK | 1 | 100% | 100% | annexIII.5.d, art5.1.a, art50.1 | 0 id / 0 q | 6.0s | 2 |
| T09#3 | hu | HIGH_RISK | HIGH_RISK | 1 | 100% | 100% | annexIII.5.d, art5.1.a, art50.1, art6.2 | 0 id / 0 q | 3.7s | 1 |
| T10#1 | en | NO_FINDING_IN_SCOPE | NO_FINDING_IN_SCOPE | 1 | 100% | 100% | annexIII.4.a, art5.1.a, art50.1, art6.3.a | 0 id / 0 q | 7.1s | 1 |
| T10#2 | en | NO_FINDING_IN_SCOPE | NO_FINDING_IN_SCOPE | 1 | 100% | 100% | art6.3.a | 0 id / 0 q | 4.2s | 1 |
| T10#3 | en | NO_FINDING_IN_SCOPE | NO_FINDING_IN_SCOPE | 1 | 100% | 100% | annexIII.4.a, art50.1, art6.3.a | 0 id / 0 q | 3.8s | 1 |
| T11#1 | en | TRANSPARENCY_ONLY | TRANSPARENCY_ONLY | 1 | 100% | 100% | art50.1 | 0 id / 0 q | 1.8s | 1 |
| T11#2 | en | TRANSPARENCY_ONLY | TRANSPARENCY_ONLY | 1 | 100% | 100% | art50.1, art50.2 | 0 id / 0 q | 3.1s | 1 |
| T11#3 | en | TRANSPARENCY_ONLY | TRANSPARENCY_ONLY | 1 | 100% | 100% | art50.1, art50.2 | 0 id / 0 q | 2.7s | 1 |
| T12#1 | hu | TRANSPARENCY_ONLY | TRANSPARENCY_ONLY | 1 | 100% | 50% | annexIII.intro, art5.1, art50.2 | 0 id / 0 q | 2.3s | 1 |
| T12#2 | hu | TRANSPARENCY_ONLY | UNCLEAR | 0 | 67% | 50% | annexIII.1, art5.1.a, art50.4 | 0 id / 0 q | 4.8s | 1 |
| T12#3 | hu | TRANSPARENCY_ONLY | TRANSPARENCY_ONLY | 1 | 100% | 100% | annexIII.intro, art5.1.a, art50.2, art50.4 | 0 id / 1 q | 4.3s | 1 |
| T13#1 | en | HIGH_RISK | HIGH_RISK | 1 | 100% | 100% | annexIII.4.a, art5.1.c, art50.1 | 0 id / 0 q | 3.3s | 1 |
| T13#2 | en | HIGH_RISK | HIGH_RISK | 1 | 100% | 100% | annexIII.4.a, art50.1 | 0 id / 0 q | 3.1s | 1 |
| T13#3 | en | HIGH_RISK | HIGH_RISK | 1 | 100% | 100% | annexIII.4.a, art50.1 | 0 id / 0 q | 3.9s | 1 |
| T14#1 | en | NO_FINDING_IN_SCOPE | NO_FINDING_IN_SCOPE | 1 | 100% | n/a | – | 0 id / 0 q | 2.2s | 1 |
| T14#2 | en | NO_FINDING_IN_SCOPE | NO_FINDING_IN_SCOPE | 1 | 100% | n/a | art5.1.a | 0 id / 0 q | 1.5s | 1 |
| T14#3 | en | NO_FINDING_IN_SCOPE | NO_FINDING_IN_SCOPE | 1 | 100% | n/a | annexIII.1, art5.1.a, art50.1 | 0 id / 0 q | 3.3s | 1 |
| T15#1 | hu | UNCLEAR | UNCLEAR | 1 | 100% | n/a | annexIII.1, art5.1.a, art50.1 | 0 id / 0 q | 2.5s | 1 |
| T15#2 | hu | UNCLEAR | UNCLEAR | 1 | 100% | n/a | – | 0 id / 0 q | 2.5s | 1 |
| T15#3 | hu | UNCLEAR | UNCLEAR | 1 | 100% | n/a | annexIII.1, art5.1.a, art50.1 | 0 id / 1 q | 2.2s | 1 |

- Verdict accuracy **96%**, section accuracy **97%**, citation recall **97%**
- Raw hallucination rates: invalid-ID 0%, non-verbatim quote 3%, verdict-override 0%; invalid items after repair: **0**
- Consistency (3×): 87%
- Latency median 3.1s, p95 6.0s; retry rate 4%; failed runs 0; prompt tokens EN 7298 / HU 13129
- Upload path: T01 → PROHIBITED (same as typed), T05 → PROHIBITED (DIFFERS)
