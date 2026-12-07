# EU AI Act Navigator

Describe an AI system (English or Hungarian) and get an assessment against Regulation (EU) 2024/1689:
prohibited practices (Art. 5), high-risk categories (Annex III, Art. 6(2)–(3)) and transparency duties (Art. 50),
every finding cited to the verbatim provision. Design: see `SPECIFICATION.md`.

## Run

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
# .env needs GROQ_API_KEY, DEEPSEEK_API_KEY, GEMINI_API_KEY (git-ignored)
.venv/bin/uvicorn app.main:app --port 8000      # then open http://localhost:8000
```

Optional `.env` settings: `PROVIDER_CHAIN` (default `groq,deepseek,gemini,gemini-lite`), `GROQ_MODEL`,
`DEEPSEEK_MODEL`, `GEMINI_MODEL`, `GEMINI_LITE_MODEL`, `DEEPSEEK_THINKING=on`, `GROQ_REASONING_EFFORT`,
`ALLOW_PROVIDER_OVERRIDE=1`, rate limits (`RATE_PER_CLIENT`, `RATE_GLOBAL_PER_MINUTE`, `RATE_GLOBAL_PER_DAY`).

## Tests and evaluation

```bash
.venv/bin/python -m pytest                                   # unit tests, no network
.venv/bin/python tests/run_eval.py --repeat 3                # 15 cases per provider -> tests/results/<date>.md
.venv/bin/python tests/run_eval.py --provider groq --cases T06,T15
```

`tests/expected_ids.json` was generated from the parser and then checked by hand against the source files.
`tests/results/<date>-reasoning.md` is the sheet for the manual reasoning-faithfulness rating (0–2).

## Layout

`app/` backend (`corpus.py` parser, `prompt.py`, `validation.py` §6 repair, `providers.py`, `assess.py` fallback,
`ratelimit.py`, `main.py`) · `app/static/` front end (plain HTML/CSS/JS, fonts self-hosted) ·
`prompts/` per-language system prompts · `data/ai-act/` corpus · `scripts/build_index.py` · `tests/`.

## Corpus update

Replace the `.md` files in `data/ai-act/en` and `hu`, update `data/ai-act/SOURCE.md` (URL, version, date),
run `python scripts/build_index.py`, update `tests/expected_ids.json` if the structure changed, run pytest,
then re-run the evaluation and review the expected values.

## Privacy

Descriptions are sent to the provider that answers: Groq, DeepSeek (servers outside the EU) or Google Gemini;
free tiers may use prompts for provider improvement. The site stores nothing and logs no description, file,
file name, IP address or model output (one structured line per request with metadata only).

## Lessons learned (prompt rules, UI test of 2026-11-12)

A UI test of the 15 cases (12 PASS, 2 PARTIAL, 1 FAIL) pointed at four general weaknesses of the first prompt.
Fixes are rules in `prompts/system_en.md` / `system_hu.md` (kept in sync; see the T15 correction under "Changes of 2026-12-07"), plus one
test-data and one robustness change.

| Cause in the prompt | Symptom | Fix |
|---|---|---|
| "If the Art. 6(3) derogation plausibly applies … use `may_apply`" | A clear Annex III match (T07) fell to `may_apply` → `UNCLEAR`; the model listed "does the derogation apply?" as missing information | Annex III match is `applies` by default; the derogation lowers it only with positive facts for 6(3)(a)–(d); a person-assessing/flagging/ranking/filtering system cannot use it; profiling stays always high-risk |
| 50(1) not described beyond "direct interaction" | Treated as conditional on users not being informed (T13: `may_apply`) | 50(1) is a design duty: `applies` for every system intended to interact directly with persons unless obvious or law-enforcement exception; "already informed" concerns compliance only |
| Same wording, too loose in the other direction | 50(1) applied to a system that only influences people (T04) | 50(1) needs a stated or clearly implied exchange (converses, answers, speaks, writes); presenting content or being "an app people use" is not interaction |
| 50(3) listed without its scope | Remote biometric identification called "categorisation" to apply 50(3) (T05) | 50(3) only for emotion recognition and biometric categorisation (with its exception); identification is neither |
| Test data: `expected_citations` for T10 listed only `art6.3.a` | Citing the equally defensible `art6.3.d` scored recall 0 | An expected entry may be a list of alternatives (`run_eval.py`, unit-tested); only T10 changed |
| Groq answers HTTP 400 `json_validate_failed` occasionally | Counted as fatal, the single forced provider failed (T05 once) | Classified as retryable (unit-tested) |

Groq `openai/gpt-oss-120b`, corpus 2026-07-27 (files in `tests/results/`):

| Run | Verdict | Sections | Citation recall | Consistency |
|---|---|---|---|---|
| UI test, before (upload, 1×) | 90% | 94% | 92% | n/a |
| Full run, before (1×) | 90% | 98% | 81% | n/a |
| T04, T05, T07, T10, T13 after (3×) | 100% | 100% | 100% | 100% |
| Full run, after (3×) | 96% | 97% | 97% | 87% |

Remaining differences: in the full ×3 run T04 once returned `UNCLEAR` and T12 twice missed `art50.4` or returned `UNCLEAR`
(T12 was not in the fixed set). The model is not deterministic: T07 and T13 passed or failed between two runs of the old prompt,
so a single run says little and the numbers above are small samples (45 runs, one provider). T05 uploaded still differs from typed in
section statuses in some runs. The Art. 50 results were not rated by hand yet.

## Changes of 2026-12-07 (after the results above)

- **Corpus:** the files held the text before Regulation (EU) 2026/1744. Art. 5(1)(ba), (bb), 5(1a), 5(1b), 6(1a)–(1c) and the new
  50(7) were added in both languages; the prompts explain how (ba)/(bb) and (1a)/(1b) belong together.
- **Test leak removed:** the Hungarian prompt contained the text of T15 as its example of a vague description, so the T15 results
  above are not valid evidence. Both prompts now use another example, and a unit test checks that no test description is in a prompt.
- **Summary:** when the backend overrides the model's verdict, the summary is replaced too.
- **Hungarian retries** no longer contain English text. **Rate limiter:** expired clients are removed from memory.

The results above were measured before these changes; the evaluation has to be run again.
