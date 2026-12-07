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
.venv/bin/python tests/run_eval.py --set extra --repeat 3    # 7 extra cases, not used for tuning the prompts
.venv/bin/python tests/run_eval.py --provider groq --cases T06,T15
.venv/bin/python scripts/check_groq.py                       # does the API key work? (also check_deepseek.py, check_gemini.py)
```

The 15 test descriptions are in `tests/cases.json`, and the extra ones are in `tests/cases_extra.json`.
[`tests/results/README.md`](tests/results/README.md) explains the result files.

`tests/expected_ids.json` was generated from the parser and then checked by hand against the source files.
`tests/results/<date>-reasoning.md` is the sheet for the manual rating of the explanations (0–2).

## Layout

`app/` backend (`corpus.py` parser, `prompt.py`, `validation.py` §6 repair, `providers.py`, `assess.py` fallback,
`ratelimit.py`, `main.py`) · `app/static/` front end (plain HTML/CSS/JS, fonts self-hosted) ·
`prompts/` per-language system prompts · `data/ai-act/` corpus · `scripts/` index builder and API key checks · `tests/`.

## Corpus update

Replace the `.md` files in `data/ai-act/en` and `hu`, update `data/ai-act/SOURCE.md` (URL, version, date),
run `python scripts/build_index.py`, update `tests/expected_ids.json` if the structure changed, run pytest,
then re-run the evaluation and review the expected values.

## Privacy

Descriptions are sent to the provider that answers: Groq, DeepSeek (servers outside the EU) or Google Gemini;
free tiers may use prompts for provider improvement. The site stores nothing and logs no description, file,
file name, IP address or model output (one structured line per request with metadata only).
This is about the app itself. The hosting provider (Render) can keep its own technical logs.

## How AI was used to build this project

This part is about the AI that helped to **develop** the project. The prompts that the website itself uses are in `prompts/`.

### Copilots and agents

| Tool | What it was used for |
|---|---|
| **Claude** (Anthropic), used as an agent with access to the project folder | Development, code review against the specification, bug fixes, unit tests, checking the legal text on EUR-Lex, documentation |
| **Hallmark**, a design skill for Claude | Visual design of the website (layout, colours, fonts) |

The models that answer on the website (Groq, DeepSeek, Gemini) are part of the product. They are not development tools.

### Key prompts

This section summarises the main instructions given to Claude in each phase of the development.

#### 1. Architecture

```
Act as a software architect. Design a website where a user describes an AI system and gets
an assessment under the EU AI Act, with cited articles.

Scope: Article 5, Annex III with Article 6(2)-(3), and Article 50. Languages: English and Hungarian.
Constraints: Python and FastAPI backend, plain HTML/CSS/JavaScript, free API tiers, no database.

Important rules:
- The user must never see an article or a quote that does not exist.
- If one AI provider fails, the next one must answer.
- API keys stay on the server, and descriptions are never stored or logged.

Write a specification with: data model, API endpoints, JSON output format, validation steps,
error handling, 15 test cases with expected results, and acceptance criteria.
List the risks and open questions. Do not write code yet.
```

**Follow-up prompts**

```
Let the user choose the language of the description. English and Hungarian need separate
prompts and legal texts, and one AI call must never mix the two languages. Check the specification file for more info.
```

```
Do not use a vector database. The legal text is short, so put all the relevant provisions
in the prompt. Give every paragraph and point a fixed ID that is the same in both languages.
```

```
Do not trust the citations of the model. Check every ID and quote against our own index,
remove the invalid ones, and calculate the final verdict from the three section results.
Add unit tests with a wrong ID and a changed quote.
```

```
Add DeepSeek as the first backup after Groq. Measure the response time with thinking on and off
in both languages, and choose the setting that fits our time limit.
```

#### 2. User interface

```
Act as a UI designer. Design a one-page website for the attached specification.
The users are students and developers, not lawyers.

Input: language choice, typed text or .txt upload, character counter, examples, Assess button.
Result: verdict first, then three sections with status, short explanation and citations
that open the original legal text.

Requirements:
- Design every state: empty, invalid input, loading, success, rate limit and error.
- Never show a status only with colour. Use an icon and text too.
- It must work with a keyboard, a screen reader and a 360 px wide screen.
- Calm and serious style, no decoration without a function.

First describe the layout and the reasons for it. Write the code after I approve it.
```

**Follow-up prompts**

```
Make two separate input views. In upload mode, hide the text box and the examples,
and show the file name, the length and a read-only preview of the text.
```

```
Do not use red and green for the verdicts. Give each verdict its own icon and border style,
so the difference is clear without colour.
```

```
Keep the user's text after every error. Add a Cancel button while the answer is loading,
and a Try again button when the AI service is not available.
```

#### 3. Testing and improving the answers

```
Run all 15 test cases through the website with file upload. For each case, compare the verdict,
the three sections and the citations with the expected values. Save one report per case
and a summary with the accuracy and the response time.
Do not change an expected value just to get a better score. There must be a legal reason for it.
```

**Follow-up prompts**

```
T07 is a clear Annex III case, but the result is "Unclear". Find the rule in the prompt that causes this.
Fix it with a general rule, not with the text of the test case, and keep both languages the same.
```

```
The model uses Article 50(1) in the wrong way: in T13 it is not sure, and in T04 it applies it
without any conversation. Explain in the prompt when a system really interacts with people.
```

```
Run the changed cases three times, then run the full test set again.
Compare the results before and after, and also list the cases that became worse.
```

### Where human checking is important

AI can write code and text quickly, but a person must check the result. All the examples below are from this project.

| Area | Why a person must check it | Example |
|---|---|---|
| **Facts and sources** | AI can work with old data without noticing it. | The source file said that the 2026 amendment was included, but the two new bans in Article 5 were missing. |
| **Expected test results** | The "correct" answer needs human judgement. | T10 accepted only Article 6(3)(a), but 6(3)(d) is also a good answer. Now both are accepted. |
| **Fair evaluation** | Good numbers can hide a mistake in the test. | The Hungarian prompt contained the text of test T15, so this result was not valid. |
| **Prompt rules** | One unclear word can change many answers. | "Plausibly applies" made the model too careful, and a clear high-risk system (T07) became "Unclear". |
| **Consistency** | Each part can look correct, but together they can disagree. | The app could show "High-risk" next to a summary saying that no provision applies. |
| **Language** | Grammar mistakes are easy to miss in generated text. | A Hungarian example said "csevegik" instead of "cseveg". |
| **Security and release** | Mistakes with keys or public access can be expensive. | Before the release, the files and the Git history were checked for API keys. |

Most of these problems were found during testing and review, and then fixed with the help of Claude. Creating the repository,
pushing the code and setting up Render with the API keys were done by hand.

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

Groq `openai/gpt-oss-120b`, legal text **before** the 2026 amendment (files in [`tests/results/`](tests/results/README.md)):

| Run | Verdict | Sections | Citation recall | Consistency |
|---|---|---|---|---|
| UI test, before (upload, 1×) | 90% | 94% | 92% | n/a |
| Full run, before (1×) | 90% | 98% | 81% | n/a |
| T04, T05, T07, T10, T13 after (3×) | 100% | 100% | 100% | 100% |
| Full run, after (3×) | 96% | 97% | 97% | 87% |
| UI test, after (upload, 1×) | 93% | 93% | 100% | n/a |

![Confusion matrices of the two UI tests](tests/results/confusion_matrix.png)

In the second UI test T07, T10 and T13 were fixed, but T04 became worse: it returned `UNCLEAR` instead of `PROHIBITED`. Three
repeats of T04 were correct, so this error comes and goes.

Remaining differences: in the full ×3 run T04 once returned `UNCLEAR` and T12 twice missed `art50.4` or returned `UNCLEAR`
(T12 was not in the fixed set). The model is not deterministic: T07 and T13 passed or failed between two runs of the old prompt,
so a single run says little and the numbers above are small samples (45 runs, one provider). T05 uploaded still differs from typed in
section statuses in some runs.

## Changes of 2026-12-07 (after the results above)

- **Corpus:** the files held the text before Regulation (EU) 2026/1744. Art. 5(1)(ba), (bb), 5(1a), 5(1b), 6(1a)–(1c) and the new
  50(7) were added in both languages; the prompts explain how (ba)/(bb) and (1a)/(1b) belong together.
- **Test leak removed:** the Hungarian prompt contained the text of T15 as its example of a vague description, so the T15 results
  above are not valid evidence. Both prompts now use another example, and a unit test checks that no test description is in a prompt.
- **Summary:** when the backend overrides the model's verdict, the summary is replaced too.
- **Hungarian retries** no longer contain English text. **Rate limiter:** expired clients are removed from memory.
- **Two more prompt rules:** a Hungarian example on the website (a game character that does not say it is an AI) returned "Unclear",
  because the model saw a possible manipulation under Art. 5(1)(a). The prompts now say that this is a matter for Art. 50(1). They also
  ask for the most specific Annex III point. This change was made after the live run below.
- **Extra test cases:** seven new cases cover provisions that the 15 cases leave out.

### Live run on 7 December (before the last prompt change)

All 15 test cases were run once on the live site on 7 December 2026 (Groq `openai/gpt-oss-120b`,
[full report](tests/results/2026-12-07-live.md)):

| Verdict accuracy | Section accuracy | Citation recall | Median response time |
|---|---|---|---|
| 97% (14 of 15 exact) | 100% | 96% | 3.0 s |

- T10 returned "Unclear", which is an accepted alternative. T12 had the correct verdict but missed Article 50(4).
- T15 was still correct after its text was removed from the prompt.
- In an extra check, an app that removes clothes from photos was correctly found to be prohibited under Article 5(1)(ba).

This is only one run per case with one provider, so it does not measure consistency. DeepSeek and Gemini have not been evaluated yet.

## Limitations

- **Dates are not checked.** "High-risk: Applies" means that the system fits a category in Annex III. The rules for these systems
  apply only from 2 December 2027.
- **Only a part of the law is covered:** Article 5, Annex III with Article 6(2)–(3), and Article 50.
- **Answers can change.** The AI model can give a different result for the same text.
- **The test results are probably a little too good,** because the prompts were improved with the same 15 cases. The extra cases
  are there to check this.
- **The legal text is a fixed copy** (consolidated version of 27 July 2026). Later changes must be added by hand.
- **The Git history is short.** The project was developed locally in November 2026, and the repository was created on 7 December 2026,
  when the project was published.
