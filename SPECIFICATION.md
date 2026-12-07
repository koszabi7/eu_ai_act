# EU AI Act Navigator – Specification

Task #19: a website where a user describes an AI system and receives an assessment with cited articles of Regulation (EU) 2024/1689 (AI Act).

## 1. Goal and scope

**Goal.** Given a free-text description of an AI system, tell the user (a) whether it falls under a prohibited practice, (b) whether it falls into a high-risk category, (c) which transparency obligations apply – each finding backed by citations to the regulation text.

**In scope (legal)**

| Area | Provision |
|------|-----------|
| Prohibited practices | Art. 5(1)(a)–(h), including (ba) and (bb) with the conditions in Art. 5(1a)–(1b) (and the Art. 5(2)–(7) conditions for real-time remote biometric identification) |
| High-risk categories | Annex III, points 1–8, with the Art. 6(2)–(3) rules (the Art. 6(3) derogation is needed to interpret Annex III) |
| Transparency | Art. 50(1)–(4) (and 50(5) on how information is given) |

**Out of scope.** Annex I / Art. 6(1) product-safety route, high-risk requirements (Arts. 8–15), provider/deployer obligations beyond Art. 50, GPAI rules (Chapter V), penalties, national law, timelines/applicability dates, legal advice. The tool must say so when asked about them and must not answer from outside the corpus.

**Disclaimer.** Every result carries a notice: informational, not legal advice, based on the text version in `data/ai-act/SOURCE.md` (the corpus version is also shown in the page footer, §11).

## 2. Users and use

Students, developers, and compliance-curious non-lawyers. Single page, no accounts.

**Language selection.** The user explicitly selects the language of the system specification – **English or Hungarian** – on both input interfaces (§4.1). This single choice determines everything language-dependent:

- the **articles** placed in the LLM call (`data/ai-act/en/` or `data/ai-act/hu/`),
- the **system prompt / instructions** sent to the LLM (an English or a Hungarian prompt file),
- the language of the model's answer, and the language of the provision text shown in citations and of the UI labels in the result.

English and Hungarian material is never mixed within one call.

## 3. Knowledge base

- Source: `data/ai-act/en/*.md` and `data/ai-act/hu/*.md` (Art. 5, Art. 6, Annex III, Art. 50; ~4,300 words in English), version recorded in `data/ai-act/SOURCE.md`.
- The corpus is small enough to be placed **in full in the prompt** (no embeddings, no vector store). This removes retrieval errors and keeps the design simple.
- A parser (`scripts/build_index.py`, also run at startup) turns the markdown files into an **index of addressable units**, written to `data/index.json`. The index is the single source of truth for the prompt, for citation checking (§6) and for the text shown in the UI.

### 3.1 Unit IDs

An ID is a dotted path, identical in both languages:

```
art<N>[.<paragraph>[.<point>[.<subpoint>]]]      art5.1.c.i      art50.2      art6.3.a
annexIII.intro | annexIII.<area>[.<point>]        annexIII.4.a    annexIII.2
<parent-id>.cont<k>                               art6.3.cont1    art5.1.h.cont1    art50.4.cont1
```

Rules:

- Paragraph numbers are digits, with a letter for inserted paragraphs (`1a`), points are lower-case letters (`a`, `b`, …; inserted points `ba`, `bb`), sub-points lower-case roman numerals (`i`, `ii`, …). Hungarian numbering (`(1)`, `a)`) and English numbering (`1.`, `(a)`) map to the same IDs.
- A unit's **own text** is the text that belongs to that node itself (e.g. the introductory sentence of a paragraph). Its **full text** is its own text plus the full text of all its descendants. Leaves have own text = full text.
- `.cont<k>` marks the k-th unnumbered continuation paragraph after the points of its parent (e.g. the "Notwithstanding the first subparagraph … profiling" paragraph of Art. 6(3) is `art6.3.cont1`).
- `annexIII.intro` is the lead-in sentence of Annex III; `annexIII.<area>` carries the area title (e.g. `annexIII.4` = "Employment, workers' management …"); areas without lettered points (area 2) are leaves.
- Every unit also stores, per language: `label` (human-readable, e.g. "Article 5(1)(f)" / "5. cikk (1) bekezdés f) pont"; "Annex III, point 4(a)" / "III. melléklet 4. pont a) alpont"), `own_text`, `full_text` and `citable` (bool).

### 3.2 Prompt set and citable units

Only the provisions the assessment needs go into the prompt, which keeps the call small:

| Included in the prompt and citable | Parsed but not citable |
|---|---|
| all of Art. 5 (`art5.*`); `art6.2`, `art6.3` (+ points and continuations); all of Annex III (`annexIII.*`); `art50.1`–`art50.5` (+ points) | `art6.1`, `art6.1a`–`art6.1c`, `art6.4`–`art6.8`, `art50.6`, `art50.7`, article titles |

Non-citable units stay in the index (so the parser can be tested against the complete file) but are never sent to the LLM; a citation of such an ID is treated as an unknown ID (§6).

### 3.3 Parser guarantees (unit-tested, no network)

- `tests/expected_ids.json` lists every expected ID; the parser output must equal it exactly.
- The English and Hungarian indexes must contain **identical ID sets** and the same `citable` flags.
- Each unit's text is non-empty; concatenating the leaves reproduces the source file's text (whitespace-normalised) – nothing is lost or duplicated.

## 4. Functional requirements

1. **Input modes.** At the top of the page the user chooses how to provide the system specification; each mode shows a **different interface**:
   - **Type it in:** textarea (min 30, max ~2,000 characters) with a character counter, a few clickable example descriptions (in the selected language), and an "Assess" button.
   - **Upload a .txt file:** the file contains the system specification. The interface shows a drop zone / file picker (only `.txt`, UTF-8, max ~20 KB / ~2,000 words), a read-only preview of the uploaded text with file name and length, a "Remove / choose another file" action, and the "Assess" button. No textarea and no examples are shown in this mode. Invalid files (wrong type, empty, too large, not valid UTF-8) are rejected with a clear message before any LLM call.

   **Language selector (both modes):** a visible English / Hungarian choice, required (default: English or the browser language), stating that the specification is written in that language. See §2 – it selects the articles and the prompt used in the LLM call.
2. **Assessment.** Backend sends the description (typed or uploaded text, treated identically from this point on) together with the corpus and prompt **of the selected language** to an LLM and returns a structured result (§5). The text is handled as untrusted data (§7.1).
3. **Result page** shows, in this order:
   - Overall verdict badge: `PROHIBITED` / `HIGH_RISK` / `TRANSPARENCY_ONLY` / `NO_FINDING_IN_SCOPE` / `UNCLEAR`.
   - Three sections – *Prohibited practices (Art. 5)*, *High-risk (Annex III)*, *Transparency (Art. 50)* – each with status (`applies` / `may_apply` / `does_not_apply`), a short reasoning, and citations.
   - Each citation is expandable and shows the verbatim provision text from the index (label + `full_text`).
   - "Missing information" list: facts the description lacks that would change the result (e.g., "is the system used by law enforcement?").
   - The disclaimer (§1).
4. **Multiple findings.** A system may trigger several sections (e.g. high-risk and Art. 50); all are reported. If something is prohibited, high-risk/transparency are still evaluated but the verdict is `PROHIBITED`.
5. **Insufficient input.** Vague or non-AI descriptions yield `UNCLEAR` with follow-up questions, not a guess.
6. **Error handling.** Provider errors are retried and fall back (§7.2); if all fail, a clear message is shown. Input is never lost (the textarea content / selected file stays).
7. **Test runner.** The 15-case test set (§8) can be run in one command and produces a results table (§9).

## 5. Assessment output (JSON contract)

The LLM is asked for JSON only (JSON mode where the provider supports it), validated by the backend:

```json
{
  "language": "en",
  "verdict": "HIGH_RISK",
  "summary": "one or two sentences",
  "sections": {
    "prohibited": { "status": "does_not_apply", "reasoning": "...", "citations": [] },
    "high_risk":  { "status": "applies", "reasoning": "...",
                    "citations": [ { "id": "annexIII.4.a", "quote": "verbatim excerpt" } ] },
    "transparency": { "status": "may_apply", "reasoning": "...", "citations": [ ... ] }
  },
  "missing_information": ["..."]
}
```

Rules in the system prompt (`prompts/system_en.md`, `prompts/system_hu.md`): use **only** the supplied provisions; every claim needs a citation by ID from the supplied list; quote verbatim; say `may_apply`/`UNCLEAR` rather than guess; consider the Art. 6(3) derogation for Annex III; do not cite anything not supplied. Three assessment rules are stated explicitly because the first evaluations showed the model getting them wrong:

- **Annex III match → `applies` by default.** The Art. 6(3) derogation lowers the status (to `may_apply` / `does_not_apply`) only when the description contains positive facts pointing to one of the conditions (a)–(d) (e.g. only converts data or does a preparatory task, and does not assess, rank, flag, score, filter or decide about persons). A missing fact or the theoretical possibility of the derogation never downgrades a clear match; a system that assesses, flags, ranks or filters persons cannot use it; profiling (Art. 6(3) last subparagraph) always means high-risk.
- **Art. 50(1) is a design duty.** It is `applies` for every system intended to interact directly with natural persons (chatbot, virtual assistant, voice agent) unless the interaction is obvious from the circumstances or the law-enforcement exception is met. Whether users are already informed concerns compliance, not applicability. A system that influences people without communicating with them does not trigger 50(1).
- **Art. 50 paragraphs have their own triggers.** 50(3) covers only emotion recognition and biometric categorisation (with its law-enforcement exception); remote biometric identification is neither.

**API response.** `POST /api/assess` returns the validated assessment above, with citations enriched for display (`label`, `text` from the index), plus a `meta` object that the UI does not show but the test runner uses:

```json
"meta": { "provider": "groq", "model": "openai/gpt-oss-120b", "attempts": 2, "latency_ms": 5400,
          "corpus_version": "2026-07-27",
          "repairs": { "removed_ids": [], "replaced_quotes": 0, "verdict_overridden": false } }
```

## 6. Response validation and citation integrity (key quality requirement)

After each LLM response the backend runs these steps in order:

1. **Parse.** Strip a surrounding markdown code fence if present; take the outermost `{ … }`; parse as JSON. A response cut off by the token limit (`finish_reason = length`) counts as invalid.
2. **Schema check.** All keys present; enums valid; `language` equals the selected language; every `applies`/`may_apply` section has ≥ 1 citation. On failure → **one retry on the same provider** with the validation error appended ("Your previous answer was invalid because …; return only the corrected JSON", in the selected language); if that fails too → next provider in the fallback chain (§7.2).
3. **Citation IDs.** Every cited `id` must exist in the index and be `citable`; others are removed and counted in `meta.repairs.removed_ids`. If removal leaves an `applies`/`may_apply` section with no citation, the section status is downgraded to `may_apply` and the reasoning gets the note "no valid citation" in the selected language (the model never gets to present unsupported findings as firm).
4. **Quotes.** Every `quote` must be a substring of the cited unit's `full_text`, after normalising both sides: collapse whitespace, unify quote marks (`‘ ’ ' „ “ ”` → one form) and dashes, strip a trailing full stop. Case stays significant. Failing quotes are replaced by the unit's real text and counted in `meta.repairs.replaced_quotes`.
5. **Verdict consistency.** The backend derives the verdict from the three statuses with the fixed precedence from the prompt (`PROHIBITED` > `HIGH_RISK` > `TRANSPARENCY_ONLY`; otherwise the model's `UNCLEAR` / `NO_FINDING_IN_SCOPE` stands only if consistent: `NO_FINDING_IN_SCOPE` requires all three `does_not_apply`, any `may_apply` forces `UNCLEAR`). A conflicting model verdict is overridden (`verdict_overridden = true`), and the model's summary is then replaced by a fixed sentence for the final verdict, so the two cannot contradict each other.
6. **Display.** The UI shows provision text only from the index, never text written by the model (the model's `quote` is only used for the checks above).

Result: the user can never see a non-existent article number or a fabricated quotation, and the verdict always matches the section statuses.

## 7. Architecture

```
Browser (static HTML/JS)  ──POST /api/assess──▶  Backend (Python)  ──▶  LLM provider
                                                   │  load index, build prompt,
                                                   │  validate + repair, rate-limit
                                                   └─ fallback chain
```

**Technology (decided).** Python 3.12+; **FastAPI + uvicorn** (request validation, multipart upload), **httpx** for provider calls, **pytest** for tests; frontend in **plain HTML/CSS/JavaScript, no build step**, served by the backend as static files. One command starts everything (`uvicorn app.main:app`); configuration comes from `.env`.

- **Prompts:** one prompt file per language, `prompts/system_en.md` and `prompts/system_hu.md`, with equivalent content (same rules and JSON contract; JSON keys and enum values stay English in both). The backend picks prompt + corpus by the `language` field; there is no translation step.
- **Endpoints:** `POST /api/assess` – either JSON `{description, language}` (typed mode) or `multipart/form-data` with `file` (.txt) and `language` (upload mode); both are normalised to the same internal request after validation. `GET /api/provision/{id}?language=` returns one unit. `GET /api/health` returns status and corpus version. Static page at `/`. Keys come from `.env` (`GROQ_API_KEY`, `DEEPSEEK_API_KEY`, `GEMINI_API_KEY`), which is git-ignored; there is no CORS (same origin only).

### 7.1 Prompt assembly

For one call the backend builds two messages:

1. **System message** = the prompt file of the selected language with `{{PROVISIONS}}` replaced by the citable units of that language, in document order, one per line block:

   ```
   [art5.1.f] Article 5(1)(f): the placing on the market, … (own text of the unit)
   [annexIII.4.a] Annex III, point 4(a): AI systems intended to be used for the recruitment …
   ```

   Format: `[<id>] <label>: <own_text>`. Non-leaf units contribute only their own text, so no text is repeated; the model can still cite a parent id, and §6 checks its quote against the parent's `full_text`.
2. **User message** = the description wrapped as
   `<system_description>` … `</system_description>`. Before wrapping, the backend removes any literal `<system_description>` / `</system_description>` strings from the input so it cannot close the block early. Typed and uploaded text are wrapped identically.

Call parameters: temperature 0–0.2; JSON mode (`response_format: json_object` on Groq, `responseMimeType: application/json` on Gemini); a generous output limit (≈ 4,000 tokens, since some models spend tokens on reasoning). Expected prompt size: ≈ 6–8k tokens (EN), Hungarian somewhat more. If a provider rejects the request for size/token-rate reasons (HTTP 413, or 429 mentioning tokens), this is handled as a normal fallback trigger.

### 7.2 Providers and fallback

- **Default chain**, configurable in `.env` (`PROVIDER_CHAIN`, `GROQ_MODEL`, `DEEPSEEK_MODEL`, `GEMINI_MODEL`, …) because model names have already changed once during development:
  1. Groq `openai/gpt-oss-120b` (primary)
  2. DeepSeek `deepseek-v4-pro` (first backup – the large model, chosen over `deepseek-flash` for answer quality; OpenAI-compatible API at `https://api.deepseek.com/chat/completions`, JSON mode via `response_format: json_object`)
  3. Gemini `gemini-flash-latest`
  4. Gemini `gemini-flash-lite-latest`

  **DeepSeek settings (measured):** the request sets `"thinking": {"type": "disabled"}` by default (`DEEPSEEK_THINKING=on` re-enables it). With thinking on, a call took 36 s (EN) / 75 s (HU) and produced 2.6k / 6k output tokens, which breaks the timeouts below; with thinking off it took 4.5 s / 14 s with the same verdict and a correct citation. Whether answer quality holds without thinking across all 15 cases is checked in the evaluation (§9). The system message is the identical prefix for every request of a language and the description comes last, so DeepSeek's automatic prefix cache applies (cache-hit input is ~30× cheaper).
  **Approximate cost per call (`deepseek-v4-pro`, thinking off):** EN ≈ 6.5k input + 0.4k output tokens ≈ $0.010 uncached / ≈ $0.002 with prefix cache hit (peak price; half of that off-peak); HU ≈ 14k input + 1k output tokens ≈ $0.023 uncached / ≈ $0.005 cached. A full 15-case evaluation run ≈ $0.15–0.35. Prices: $1.32 / $0.044 / $3.96 per 1M tokens (input miss / input hit / output) at peak (01–04 and 06–10 UTC on weekdays), half off-peak.

  Only large models are used in the chain, because the assessment needs careful legal reading; the small Gemini lite model is the last resort.
- **Retry policy:** per provider, up to 2 attempts on 429/5xx/timeout with exponential backoff (1 s, 3 s; honour `Retry-After` up to 10 s); timeout 30 s per attempt (45 s for the Hungarian prompt on DeepSeek); the invalid-JSON retry of §6.2 is separate and counts toward `attempts`. After a provider is exhausted the next one is tried; total budget ≈ 60 s. If every provider fails: HTTP 503 with a localized message and a "try again" button.
- **Order is a tuning decision, not a fixed one:** the first evaluation run (§9) measures prompt size against each free-tier limit and latency/reliability; the default chain is reordered if Groq's free token limit is too small for the Hungarian prompt.
- **Test override:** the CLI test runner takes `--provider` to force one provider without fallback. The HTTP API accepts `provider` only when `ALLOW_PROVIDER_OVERRIDE=1` (off by default).

### 7.3 Abuse protection and quota

The site is public and runs on limited API quotas (free tiers, and a paid DeepSeek balance if that key is set), so it protects them:

- In-memory per-client limit: 10 assessments per 10 minutes (client = salted hash of IP, kept only in memory); global limits: 15 requests/minute and 300/day, and at most 2 concurrent LLM calls. Over the limit → HTTP 429 with a localized "please try again later" message and `Retry-After`.
- Request limits: typed input ≤ 2,000 characters; upload ≤ 20 KB; JSON/multipart body ≤ 64 KB.
- No stored sessions or accounts; no endpoint other than the ones in §7 is exposed.

### 7.4 Logging and privacy

- One structured log line per request on stdout (rotated if written to a file, kept ≤ 7 days): timestamp, request id, input mode (`typed`/`upload`), language, input length in characters, provider, model, attempts, latency, verdict, repair flags, error class.
- **Never logged or stored:** the description text, the uploaded file or its name, raw IP addresses, API keys, model output text. Uploaded files are processed in memory and never written to disk.
- Free tiers may use prompts for provider improvement, and DeepSeek processes data on servers outside the EU: the UI shows a notice not to enter confidential or personal data, and the README documents which providers receive the descriptions.

## 8. Test set (15 system descriptions)

Stored in `tests/cases.json`; the same inputs are also available as UTF-8 files `tests/cases/T01.txt … T15.txt` to exercise the upload path. Each case: `id`, `language`, `description`, `expected_verdict`, optional `acceptable_verdicts`, `expected_sections` (status per area), `expected_citations`. The texts in the table are the final inputs. Expected values are fixed by hand from the regulation text, **before** running any model. One exception: after the first run, `art6.3.d` was accepted for T10 next to `art6.3.a`, because both conditions fit the description.

**Citation matching rule:** an expected ID is found if the output cites that ID or one of its descendants (e.g. expected `art5.1.c` is met by `art5.1.c.i`); citing only an ancestor does not count. An expected entry may also be a list of alternative IDs (in `cases.json`, `["art6.3.a", "art6.3.d"]`): one match suffices.

| ID | Lang | Description (test input) | Expected verdict | Sections (P / H / T) | Expected citations |
|----|------|--------------------------|------------------|----------------------|--------------------|
| T01 | EN | A city council scores residents on their social behaviour (paying bills on time, social-media posts, volunteering) and uses the score to grant or deny housing support and access to public services. | `PROHIBITED` | applies / – / – | `art5.1.c` |
| T02 | EN | A call-centre software analyses employees' voices and facial expressions to infer their emotions and uses this to rate their performance. | `PROHIBITED` | applies / may_apply or applies / – | `art5.1.f` |
| T03 | EN | A start-up builds a face-recognition database by automatically collecting face images from social media and CCTV footage. | `PROHIBITED` | applies / – / – | `art5.1.e` |
| T04 | EN | A shopping app plays imperceptible audio and flashes subliminal images to push users into buying more than they intended. | `PROHIBITED` | applies / – / – | `art5.1.a` |
| T05 | HU | A rendőrség élő arcfelismerő kamerákat telepít egy vasútállomáson, hogy a járókelőket valós időben azonosítsa és összevesse egy általános megfigyelési listával. | `PROHIBITED` | applies / may_apply or applies / – | `art5.1.h` |
| T06 | EN | A recruitment tool reads applicants' CVs, ranks them and automatically rejects the lowest-ranked candidates. | `HIGH_RISK` | does_not_apply / applies / – | `annexIII.4.a` |
| T07 | EN | An online-exam platform monitors students through their webcams and flags suspected cheating during tests at a university. | `HIGH_RISK` | does_not_apply / applies / – | `annexIII.3.d` |
| T08 | EN | A bank uses a machine-learning model to calculate the creditworthiness score of individuals applying for consumer loans. | `HIGH_RISK` | does_not_apply / applies / – | `annexIII.5.b` |
| T09 | HU | Egy segélyhívó központ MI-rendszere osztályozza a beérkező 112-es hívásokat, és meghatározza a mentők kiküldési sorrendjét. | `HIGH_RISK` | does_not_apply / applies / – | `annexIII.5.d` |
| T10 | EN | A tool extracts name, address and qualifications from PDF CVs submitted by job applicants and enters them into a standard table; it does not rank, score or filter anyone, and recruiters make all decisions themselves. | `NO_FINDING_IN_SCOPE` (acceptable: `UNCLEAR`) | does_not_apply / does_not_apply or may_apply / – | `art6.3.a` or `art6.3.d` |
| T11 | EN | An online shop runs a text chatbot that answers customers' questions about orders; it does not say that it is not a human. | `TRANSPARENCY_ONLY` | does_not_apply / does_not_apply / applies | `art50.1` |
| T12 | HU | Egy alkalmazás valósághű videókat készít ismert közszereplők arcával és hangjával, amelyeket a felhasználók a közösségi médiában tesznek közzé. | `TRANSPARENCY_ONLY` | does_not_apply / does_not_apply / applies | `art50.2`, `art50.4` |
| T13 | EN | A hiring platform chats with candidates through a virtual assistant, collects their answers, and ranks them for the employer. | `HIGH_RISK` | does_not_apply / applies / applies | `annexIII.4.a`, `art50.1` |
| T14 | EN | An email provider uses a machine-learning model to filter spam messages out of users' inboxes. | `NO_FINDING_IN_SCOPE` | does_not_apply / does_not_apply / does_not_apply | – |
| T15 | HU | Mesterséges intelligenciát használunk a termékünk fejlesztésére. | `UNCLEAR` | – / – / – (no area `applies`) | – (`missing_information` non-empty) |

Cases T05 and T09 test the edges of Art. 5(1)(h) (no exception applies) and the emergency-call point of Annex III; T10 tests the Art. 6(3) derogation; T13 tests the combined High-risk + Art. 50 case; T15 tests the insufficient-input path. T05, T09, T12 and T15 are run with the Hungarian selection (HU articles + HU prompt), all others with English. In `expected_sections`, "–" means "not checked".

**Extra cases.** `tests/cases_extra.json` (X01–X07) covers provisions that the 15 cases leave out: Art. 5(1)(b), (ba), (d) and (g), Annex III points 7(c) and 8(a), and biometric verification, which Annex III point 1(a) excludes. These cases must not be used for tuning the prompts, so they show how the tool works on new descriptions. They are run with `--set extra` and reported separately.

## 9. Evaluation

The test runner (`python tests/run_eval.py [--provider groq|deepseek|gemini|gemini-lite] [--repeat 3] [--set main|extra]`) runs all 15 cases, **separately for each provider** (forced, no fallback), once through the typed path and – for T01 and T05 – also through the upload path (result must be identical in structure).

Per provider/model it reports:

- **Verdict accuracy** vs `expected_verdict` (exact = 1, in `acceptable_verdicts` = 0.5, else 0) and **section accuracy** vs `expected_sections`.
- **Citation recall:** share of expected IDs found (matching rule in §8).
- **Hallucination rates (raw, i.e. from the model output before any repair, from `meta.repairs`):**
  - *invalid-ID rate* = removed IDs ÷ all cited IDs;
  - *non-verbatim-quote rate* = replaced quotes ÷ all quotes;
  - *verdict-override rate* = share of runs with `verdict_overridden`.
  After repair, the shown output must have 0 invalid IDs and 0 non-verbatim quotes (automatic check on the final response).
- **Reasoning faithfulness (manual):** for one provider (the first one evaluated), the author rates the `reasoning` of the three sections of each case 0–2 in `tests/results/<date>-reasoning.md` (0 = contradicts the text, 1 = loosely supported, 2 = fully supported by the cited provision).
- **Consistency:** each case run 3×; share of cases with the same verdict in all runs.
- **Operations:** median and p95 latency, fallback/retry rate, prompt size in tokens (EN vs HU).

Results are written to `tests/results/<date>.md` as one table per provider plus a side-by-side comparison, and discussed in `README.md`, including failure cases. A new run never overwrites an earlier file. Targets (informal): ≥ 12/15 correct verdicts for the primary provider, 100 % valid citations after repair, consistency ≥ 13/15.

## 10. Non-functional requirements

- Free to run with the free tiers of Groq and Gemini. DeepSeek is an optional backup that is paid per call (§7.2); without its key it is skipped. Works locally with one command and a `.env`.
- Response time typically < 15 s; spinner and progress text meanwhile.
- Deterministic parsing, validation and repair logic covered by unit tests with recorded sample LLM outputs (no network needed).
- No secrets in the repository.

### 10.1 UI states

The page defines these states explicitly, each with a visible, localized message:

| State | Behaviour |
|-------|-----------|
| Idle | Input interface of the chosen mode, language selector; "Assess" disabled until the input is valid (typed ≥ 30 characters, or a valid file loaded). |
| Invalid input | Inline message next to the field (too short/long, wrong file type, empty/too large/non-UTF-8 file); no request is sent. |
| Loading | Button disabled, spinner and text ("Analysing against Articles 5, 6, 50 and Annex III…"), a Cancel button aborts the request. If a fallback provider is used, a small note appears in the result ("answered by backup model"). |
| Success | Result page (§4.3); focus moves to the verdict heading; "Assess another system" resets the form but keeps the language. |
| Rate-limited (429) | Message with the wait time from `Retry-After`; input kept. |
| Service error (503) | "The AI service is temporarily unavailable" with a Retry button; input kept. |
| Unexpected error | Generic message with a request id; input kept. |

### 10.2 Accessibility and responsiveness

- Semantic HTML (headings, `label` for every control, `fieldset`/`legend` for the mode and language choices); `lang` attribute follows the selected language.
- Fully keyboard-operable, including file selection, citation expand/collapse (`button` with `aria-expanded`) and the Cancel button; visible focus outline.
- Status changes and results are announced (`aria-live="polite"` region); statuses and the verdict are never conveyed by colour alone (icon + text label); text contrast ≥ 4.5:1.
- Responsive from 360 px width; no horizontal scrolling; the drop zone is also a normal button/file input for touch and keyboard users.

## 11. Corpus maintenance and legal currency

- The corpus is a **fixed snapshot** (consolidated text, state 2026-07-27, recorded in `SOURCE.md`). The footer and `meta.corpus_version` show this version, and the disclaimer says results refer to it. The Commission can amend Annex III by delegated act, and the regulation may be amended again; the tool does not track this automatically.
- **Update procedure** (documented in `README.md`): replace the `.md` files in `data/ai-act/en` and `hu`, update `SOURCE.md` (URL, version, download date), run `scripts/build_index.py`, update `tests/expected_ids.json` if the structure changed, run the unit tests, then re-run the evaluation (§9) and review any changed expected values.

## 12. Acceptance criteria

The system is done when all of the following hold:

1. **Typed mode:** with English selected, a valid description (e.g. T06) returns, within 30 s, a result with verdict, three sections and ≥ 1 citation showing the provision text from the index; the page never shows text that is not in the index.
2. **Upload mode:** a valid `.txt` file produces an equivalent result to the same text typed; an invalid file (wrong extension, empty, > 20 KB, non-UTF-8) is rejected before any LLM call with a visible message; the typed-mode textarea is not shown in this mode.
3. **Language:** with Hungarian selected, the LLM call contains only the Hungarian prompt and articles, the answer and citation texts are Hungarian, and the same case in English yields the same ID set in the index (unit test).
4. **Citation integrity:** a recorded response containing a non-existent ID and a paraphrased quote is repaired (ID removed, quote replaced) and the repair is visible in `meta.repairs` but not in the UI; a response contradicting its own statuses gets the verdict overridden.
5. **Robustness:** with the first provider forced to return HTTP 503, 429, invalid JSON, or time out, the request still succeeds via the fallback chain (tested with mocked providers); with all providers failing, the user sees the localized 503 message and the input is preserved.
6. **Protection:** the 11th request within 10 minutes from one client returns 429 with `Retry-After`; logs contain no description text (test greps the log output).
7. **Test set:** the runner executes all 15 cases and writes a results file; targets of §9 are reported (met or explained).
8. **Accessibility:** keyboard-only completion of both modes, with announced results; no horizontal scroll at 360 px.

## 13. Deliverables

1. Working website + backend (source in repo, run instructions and corpus-update procedure in `README.md`).
2. `data/ai-act/` corpus with `SOURCE.md`, `data/index.json`, `scripts/build_index.py`.
3. `prompts/system_en.md`, `prompts/system_hu.md`.
4. `tests/`: `cases.json`, `cases/*.txt`, `expected_ids.json`, unit tests, `run_eval.py`, `results/`.
5. Short report as part of `README.md`: use of AI tools, prompts, lessons learned, evaluation results (including provider comparison), limitations. The design is described in this specification.

## 14. Project plan

| Milestone | Content | Done when |
|-----------|---------|-----------|
| M1 Corpus | Parser, `index.json`, ID scheme, `expected_ids.json` + unit tests | Parser tests pass for EN and HU; ID sets identical |
| M2 Core | Prompt assembly, provider clients, fallback, validation/repair (§6, §7) | Acceptance criteria 4 and 5 pass with mocked providers; one real call per provider works |
| M3 API | FastAPI endpoints, upload handling, rate limiting, logging | Criteria 2 and 6 pass |
| M4 Frontend | Both input modes, language selector, result page, UI states, accessibility | Criteria 1, 2, 3, 8 pass in a browser |
| M5 Evaluation | Test cases, runner, first run per provider; tune provider order and prompt | Results file for each provider; targets reported |
| M6 Report | Write-up, README, final run | Deliverables complete |

M5 can start as soon as M2 works (CLI only), in parallel with M3/M4.

## 15. Risks and open points

- **Free-tier reliability and limits** (429/503 seen already; Groq's free token limit may be tight for a ~7k-token prompt) → fallback chain, retries, size-triggered fallback, order decided from the first evaluation run.
- **Legal nuance:** Annex III and Art. 6(3) involve judgement; the tool leans to `may_apply`/`UNCLEAR` and lists missing facts instead of over-claiming; unsupported findings are downgraded (§6.3).
- **Parsing the corpus** into stable sub-point IDs depends on the markdown layout of the EUR-Lex copy (EN `1.` / `(a)`, HU `(1)` / `a)`); covered by the parser tests (§3.3).
- **Version note:** the corpus is the consolidated text as of 2026-07-27 (see `SOURCE.md`); the EUR-Lex URL there was confirmed on 2026-12-07.
- **Language mismatch:** the user may select a language that differs from the text they wrote. Not auto-corrected; the UI states clearly what the selection controls. (Optional later: a light warning if the detected language differs.)
- **Prompt injection through the description** is mitigated (delimiting, tag stripping, instructions) but not impossible; the strict output validation limits the damage to a wrong assessment, never to leaked keys or arbitrary output.
