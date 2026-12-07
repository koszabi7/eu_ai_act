# EU AI Act Navigator

**Live site: <https://eu-ai-act-njm7.onrender.com>**

This website helps you check an AI system against the EU AI Act (Regulation (EU) 2024/1689). You describe the system in
English or Hungarian, and the site tells you if it finds:

- a **prohibited practice** (Article 5),
- a **high-risk category** (Annex III, with Article 6(2)–(3)),
- a **transparency duty** (Article 50).

You can open the original legal text behind each citation. The result is for information only. It is not legal advice.

The full design is in [`SPECIFICATION.md`](SPECIFICATION.md).

## How to use the website

You do not need an account or an API key.

1. **Open the [live site](https://eu-ai-act-njm7.onrender.com).** It runs on a free server that goes to sleep when nobody uses it,
   so the first page load can take about a minute.
2. **Choose the language of your description:** *English* or *Magyar*. The page, the legal text and the answer will all use
   this language, so write your description in the same one.
3. **Choose how to give the description:**
   - **Type it in:** write 30 to 2,000 characters, or click one of the examples.
   - **Upload a .txt file:** drop a file on the page or click *Choose file*. It must be UTF-8 text, at most 20 KB and
     2,000 words. You can check the text before you send it.
4. **Click *Assess*.** The answer usually arrives in a few seconds. You can click *Cancel* if you want to stop waiting.
5. **Read the verdict** at the top of the result page (see the table below).
6. **Read the three sections.** Each one says *Applies*, *May apply* or *Does not apply*, and explains why.
7. **Click a citation**, for example *Annex III, point 4(a)*, to open the original text of the law.
8. **Check "Missing information"**, if it is there. It lists facts that could change the result. Click *Edit description*, add
   these facts and assess the system again.
9. **Click *Assess another system*** to start again with an empty form.

### What the verdicts mean

| Verdict | Meaning |
|---|---|
| Prohibited practice | At least one ban in Article 5 applies. |
| High-risk | The system belongs to a high-risk category in Annex III. |
| Transparency obligations only | People must be informed about the AI or its content (Article 50), but the other two areas do not apply. |
| No finding in scope | None of the three areas applies. Other parts of the law can still be relevant. |
| Unclear | The description is too general, or an important fact is missing. |

### Tips for a good description

- Say **what the system does**, **who uses it** and **who is affected**.
- Say **what happens with the result**. For example, does the system decide alone, or does a person decide?
- Do not enter personal or confidential data, because the text is sent to external AI providers (see [Privacy](#privacy)).

### Example

Choose *English* and *Type it in*, then paste this text:

> A recruitment tool reads applicants' CVs, ranks them and automatically rejects the lowest-ranked candidates.

This is the result from the live site on 7 December 2026:

| Part | Result | Citation |
|---|---|---|
| **Verdict** | **High-risk** | |
| Prohibited practices | Does not apply | none |
| High-risk | Applies: the tool is used to select job applicants | Annex III, point 4(a) |
| Transparency | Does not apply: the tool does not talk to people or create content | none |

The explanations in the table are shortened. The AI model can use different words each time, and sometimes the result can also
be different.

### If something goes wrong

| Problem | What to do |
|---|---|
| The *Assess* button is grey | Write at least 30 characters, or choose a valid `.txt` file. |
| "Too many requests" | Wait for the time shown in the message. One visitor can send 10 requests in 10 minutes. |
| "The AI service is temporarily unavailable" | Click *Try again*. Your text is not lost. |

## Run it on your own computer

You need Python 3.12 or newer and at least one API key (Groq, DeepSeek or Gemini). Download the project first:

```bash
git clone https://github.com/koszabi7/eu_ai_act.git
cd eu_ai_act
```

Create a file called `.env` in this folder and add your keys. Providers without a key are skipped. Git ignores this file, so
your keys are not uploaded.

```
GROQ_API_KEY=your_key
DEEPSEEK_API_KEY=your_key
GEMINI_API_KEY=your_key
```

Then install the packages and start the site:

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn app.main:app --port 8000
```

Open <http://localhost:8000> in your browser.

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
