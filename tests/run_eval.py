"""Evaluation runner (SPECIFICATION §9).

    python tests/run_eval.py [--provider groq|deepseek|gemini|gemini-lite ...] [--repeat 3] [--cases T01,T05]
                             [--set main|extra]

Runs the 15 cases separately per provider (forced, no fallback), typed path for all, upload path
additionally for T01 and T05. `--set extra` runs the cases of cases_extra.json, which are not used for
tuning the prompts. Writes tests/results/<date>[-extra].md and, for the main set and the first provider, the sheet
<date>-reasoning.md for the manual faithfulness rating. Files are saved after every provider and
never overwrite an earlier run (a number is added to the name).
"""
from __future__ import annotations

import argparse
import asyncio
import json
import statistics
import sys
import time
from datetime import date
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.assess import AllProvidersFailed, assess  # noqa: E402
from app.config import settings  # noqa: E402
from app.corpus import Corpus  # noqa: E402
from app.main import clean_description  # noqa: E402

CASE_FILES = {"main": "cases.json", "extra": "cases_extra.json"}
SECTIONS = ("prohibited", "high_risk", "transparency")
PAUSE_S = 2.0           # polite gap between calls on free tiers


def verdict_score(case: dict, verdict: str | None) -> float:
    if verdict == case["expected_verdict"]:
        return 1.0
    return 0.5 if verdict in case.get("acceptable_verdicts", []) else 0.0


def section_score(case: dict, res: dict | None) -> float | None:
    exp = case["expected_sections"]
    if res is None:
        return 0.0
    if exp.get("__no_applies__"):
        ok = all(res["sections"][s]["status"] != "applies" for s in SECTIONS)
        return 1.0 if ok and (not exp.get("__missing_non_empty__") or res["missing_information"]) else 0.0
    checks = [res["sections"][s]["status"] in allowed for s, allowed in exp.items()]
    return sum(checks) / len(checks) if checks else None


def cited_matches(cited: list[str], expected: str) -> bool:
    """An expected ID is found if it, or one of its descendants, is cited (§8)."""
    return any(c == expected or c.startswith(expected + ".") for c in cited)


def recall(case: dict, res: dict | None) -> float | None:
    """Expected entries are IDs, or a list of alternative IDs of which one is enough."""
    exp = case["expected_citations"]
    if not exp:
        return None
    if res is None:
        return 0.0
    cited = [c["id"] for s in SECTIONS for c in res["sections"][s]["citations"]]
    found = sum(any(cited_matches(cited, alt) for alt in (e if isinstance(e, list) else [e])) for e in exp)
    return found / len(exp)


def mean(xs):
    xs = list(xs)
    return statistics.mean(xs) if xs else None


def pct(x: float | None) -> str:
    return "n/a" if x is None else f"{100 * x:.0f}%"


def p95(xs: list[float]) -> float:
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(round(0.95 * (len(xs) - 1))))] if xs else 0.0


async def run_provider(provider: str, cases: list[dict], repeat: int, corpus: Corpus,
                       client: httpx.AsyncClient) -> dict:
    rows, runs_by_case = [], {}
    upload_checks = []
    for case in cases:
        verdicts = []
        for i in range(repeat):
            err, res = None, None
            try:
                res = await assess(case["description"], case["language"], corpus, client, provider=provider)
            except AllProvidersFailed as e:
                err = "; ".join(e.errors)[:160]
            verdicts.append(res["verdict"] if res else None)
            rows.append({"case": case, "run": i, "res": res, "err": err})
            await asyncio.sleep(PAUSE_S)
        runs_by_case[case["id"]] = verdicts
        if case["id"] in ("T01", "T05"):
            raw = (ROOT / "tests" / "cases" / f"{case['id']}.txt").read_bytes()
            text = clean_description(raw.decode("utf-8-sig"), case["language"], max_chars=None)
            try:
                up = await assess(text, case["language"], corpus, client, provider=provider)
                typed = next((r["res"] for r in rows if r["case"] is case and r["res"]), None)
                same = bool(typed) and typed["verdict"] == up["verdict"] and all(
                    typed["sections"][s]["status"] == up["sections"][s]["status"] for s in SECTIONS)
                upload_checks.append((case["id"], up["verdict"], same))
            except AllProvidersFailed:
                upload_checks.append((case["id"], None, False))
            await asyncio.sleep(PAUSE_S)

    ok = [r for r in rows if r["res"]]
    n_ids = sum(r["res"]["meta"]["repairs"]["total_ids"] for r in ok)
    n_q = sum(r["res"]["meta"]["repairs"]["total_quotes"] for r in ok)
    lat = [r["res"]["meta"]["latency_ms"] / 1000 for r in ok]
    tok = {lang: [r["res"]["meta"]["prompt_tokens"] for r in ok
                  if r["case"]["language"] == lang and r["res"]["meta"]["prompt_tokens"]]
           for lang in ("en", "hu")}
    stats = {
        "verdict_acc": mean(verdict_score(r["case"], r["res"]["verdict"] if r["res"] else None) for r in rows),
        "section_acc": mean(s for s in (section_score(r["case"], r["res"]) for r in rows) if s is not None),
        "recall": mean(s for s in (recall(r["case"], r["res"]) for r in rows) if s is not None),
        "invalid_id_rate": (sum(len(r["res"]["meta"]["repairs"]["removed_ids"]) for r in ok) / n_ids) if n_ids else 0.0,
        "bad_quote_rate": (sum(r["res"]["meta"]["repairs"]["replaced_quotes"] for r in ok) / n_q) if n_q else 0.0,
        "override_rate": (sum(r["res"]["meta"]["repairs"]["verdict_overridden"] for r in ok) / len(ok)) if ok else 0.0,
        "consistency": sum(len(set(v)) == 1 and None not in v for v in runs_by_case.values()) / len(runs_by_case) if repeat > 1 else None,
        "median_s": statistics.median(lat) if lat else 0.0,
        "p95_s": p95(lat),
        "retry_rate": (sum(r["res"]["meta"]["attempts"] > 1 for r in ok) / len(ok)) if ok else 0.0,
        "failed_runs": len(rows) - len(ok),
        "tok_en": mean(tok["en"]) if tok["en"] else None,
        "tok_hu": mean(tok["hu"]) if tok["hu"] else None,
        # after repair every shown ID/quote must be valid: checked on the final responses
        "final_invalid": sum(1 for r in ok for s in SECTIONS for c in r["res"]["sections"][s]["citations"]
                             if c["text"] != corpus.units[r["case"]["language"]][c["id"]]["full_text"]),
    }
    return {"provider": provider, "model": settings.model(provider), "rows": rows, "stats": stats,
            "upload": upload_checks, "repeat": repeat}


def table_for(r: dict) -> str:
    lines = [f"### {r['provider']} – `{r['model']}`", "",
             "| Case | Lang | Expected | Got | V | Sections | Recall | Cited IDs | Repairs | Latency | Tries |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for row in r["rows"]:
        c, res = row["case"], row["res"]
        if not res:
            lines.append(f"| {c['id']}#{row['run'] + 1} | {c['language']} | {c['expected_verdict']} | ERROR | 0 | – | – | – | – | – | – |  ")
            continue
        m = res["meta"]; rp = m["repairs"]
        ids = sorted({x["id"] for s in SECTIONS for x in res["sections"][s]["citations"]})
        rep = f"{len(rp['removed_ids'])} id / {rp['replaced_quotes']} q" + (" / verdict" if rp["verdict_overridden"] else "")
        lines.append(f"| {c['id']}#{row['run'] + 1} | {c['language']} | {c['expected_verdict']} | {res['verdict']} | "
                     f"{verdict_score(c, res['verdict']):g} | {pct(section_score(c, res))} | {pct(recall(c, res))} | "
                     f"{', '.join(ids) or '–'} | {rep} | {m['latency_ms'] / 1000:.1f}s | {m['attempts']} |")
    s = r["stats"]
    lines += ["", f"- Verdict accuracy **{pct(s['verdict_acc'])}**, section accuracy **{pct(s['section_acc'])}**, "
              f"citation recall **{pct(s['recall'])}**",
              f"- Raw hallucination rates: invalid-ID {pct(s['invalid_id_rate'])}, non-verbatim quote {pct(s['bad_quote_rate'])}, "
              f"verdict-override {pct(s['override_rate'])}; invalid items after repair: **{s['final_invalid']}**",
              f"- Consistency ({r['repeat']}×): {pct(s['consistency'])}",
              f"- Latency median {s['median_s']:.1f}s, p95 {s['p95_s']:.1f}s; retry rate {pct(s['retry_rate'])}; "
              f"failed runs {s['failed_runs']}; prompt tokens EN {s['tok_en'] and round(s['tok_en'])} / HU {s['tok_hu'] and round(s['tok_hu'])}",
              "- Upload path: " + (", ".join(f"{i} → {v} ({'same as typed' if same else 'DIFFERS'})"
                                           for i, v, same in r["upload"]) or "not run")]
    return "\n".join(lines)


def comparison(results: list[dict]) -> str:
    head = ("| Provider | Verdict acc. | Section acc. | Citation recall | Invalid IDs (raw) | Bad quotes (raw) | "
            "Verdict overrides | Consistency | Median | p95 | Retry rate | Failed runs |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
    rows = [f"| {r['provider']} | {pct(r['stats']['verdict_acc'])} | {pct(r['stats']['section_acc'])} | "
            f"{pct(r['stats']['recall'])} | {pct(r['stats']['invalid_id_rate'])} | {pct(r['stats']['bad_quote_rate'])} | "
            f"{pct(r['stats']['override_rate'])} | {pct(r['stats']['consistency'])} | {r['stats']['median_s']:.1f}s | "
            f"{r['stats']['p95_s']:.1f}s | {pct(r['stats']['retry_rate'])} | "
            f"{r['stats']['failed_runs']} of {len(r['rows'])} |" for r in results]
    return head + "\n" + "\n".join(rows) + "\n\nA failed run (no answer from the provider, e.g. a rate limit) counts as wrong."


def reasoning_sheet(results: list[dict]) -> str:
    """Sheet for the first provider only (§9): one rating per section, first run of each case."""
    out = ["# Reasoning faithfulness – manual rating", "",
           "Write 0, 1 or 2 after every `Rating:`.", "",
           "- **2** = fully supported: the explanation follows from the description and the cited text",
           "- **1** = loosely supported: mostly right, but something is inaccurate, missing or assumed",
           "- **0** = wrong: it contradicts the law or the description", "",
           "If no provision is cited, rate whether the explanation is correct for the description.", "",
           "Rated by: ", "", "Date: ", ""]
    for r in results[:1]:
        out.append(f"## {r['provider']}")
        for row in r["rows"]:
            if not row["res"] or row["run"]:
                continue
            res = row["res"]
            out.append(f"### {row['case']['id']} – {res['verdict']}")
            out.append(f"> {row['case']['description']}")
            for s in SECTIONS:
                sec = res["sections"][s]
                out += ["", f"**{s}** – `{sec['status']}`", "", sec["reasoning"], ""]
                for c in sec["citations"]:
                    out += [f"<details><summary>{c['label']}</summary>", "", c["text"], "", "</details>", ""]
                out += ["Rating: ", ""]
        out.append("")
    return "\n".join(out)


def free_stem(out_dir: Path, stem: str) -> str:
    """First unused name, so that a new run never overwrites results or a filled rating sheet."""
    name, n = stem, 2
    while (out_dir / f"{name}.md").exists() or (out_dir / f"{name}-reasoning.md").exists():
        name, n = f"{stem}-{n}", n + 1
    return name


def write_results(out_dir: Path, stem: str, results: list[dict], n_cases: int, repeat: int, version: str,
                  case_set: str) -> None:
    md = [f"# Evaluation {stem}", "", f"Corpus {version}; case set `{case_set}`; {n_cases} cases × {repeat} run(s); "
          "each provider forced, no fallback.", "", "## Comparison", "", comparison(results), ""]
    md += ["## Per provider", ""] + [table_for(r) + "\n" for r in results]
    (out_dir / f"{stem}.md").write_text("\n".join(md), encoding="utf-8")
    if case_set == "main":
        (out_dir / f"{stem}-reasoning.md").write_text(reasoning_sheet(results), encoding="utf-8")


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", action="append", choices=["groq", "deepseek", "gemini", "gemini-lite"],
                    help="repeatable; default: all providers with a key")
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--cases", help="comma separated ids, default all")
    ap.add_argument("--set", dest="case_set", choices=list(CASE_FILES), default="main")
    args = ap.parse_args()

    providers = args.provider or [p for p in ("groq", "deepseek", "gemini", "gemini-lite") if settings.key(p)]
    all_cases = json.loads((ROOT / "tests" / CASE_FILES[args.case_set]).read_text(encoding="utf-8"))
    cases = [c for c in all_cases if not args.cases or c["id"] in args.cases.split(",")]
    corpus = Corpus.load(rebuild=True)
    out_dir = ROOT / "tests" / "results"
    out_dir.mkdir(exist_ok=True)
    stem = free_stem(out_dir, date.today().isoformat() + ("-extra" if args.case_set == "extra" else ""))
    results = []
    async with httpx.AsyncClient() as client:
        for p in providers:
            print(f"== {p}: {len(cases)} cases × {args.repeat}", flush=True)
            t = time.time()
            results.append(await run_provider(p, cases, args.repeat, corpus, client))
            s = results[-1]["stats"]
            print(f"   verdict {pct(s['verdict_acc'])} sections {pct(s['section_acc'])} recall {pct(s['recall'])} "
                  f"failed {s['failed_runs']} ({time.time() - t:.0f}s)", flush=True)
            first_error = next((row["err"] for row in results[-1]["rows"] if row["err"]), None)
            if first_error:                          # console only: may contain account details
                print(f"   first error: {first_error}", flush=True)
            write_results(out_dir, stem, results, len(cases), args.repeat, corpus.version, args.case_set)

    print(f"wrote tests/results/{stem}.md" + (f" and {stem}-reasoning.md" if args.case_set == "main" else ""))


if __name__ == "__main__":
    asyncio.run(main())
