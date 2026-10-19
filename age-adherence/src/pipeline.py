"""Image -> explainer narration -> age-adherence scoring.

Conditions:
  B0  naive prompt            "Explain this textbook page."
  B1  age-told prompt         "Explain this textbook page to my 6-year-old child."
  S   structured prompt       rules + JSON storyboard (one shot)
  SL  structured + loop       S, then readability check + fact check; rewrite up to 2 times,
                              keeping a rewrite only if it scores better
  S2  v2: page reader + context-rich writer (no hand labels anywhere)
  SL2 v2 + loop: fact check against the model's own page reading, not our labels

Usage (one run; repeat with --out results_api/run2 etc. for more runs):
  python src/pipeline.py generate --model claude-haiku-4-5 --judge-model claude-sonnet-5-5 --out results_api/run1
  python src/pipeline.py judge    --model claude-sonnet-5-5 --repeats 3 --out results_api/run1
  python src/evaluate.py results_api/run1 results_api/run2 results_api/run3
Outputs: <out>/raw/<condition>/<page>.txt, <out>/loop/<page>.json, <out>/judge/<page>.json
"""
import argparse
import json
import random
import re
import statistics as st
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import metrics  # noqa: E402
import prompts  # noqa: E402

PAGES = json.loads((ROOT / "pages" / "pages.json").read_text())
MAX_REWRITES = 2
JUDGE_KEYS = ["age_fit", "accuracy", "focus", "engagement"]


def select_pages(args):
    return [p for p in PAGES if (not args.pages or p["id"] in args.pages)
            and (not args.set or p.get("set") == args.set)]


def parse_json(reply):
    return json.loads(re.search(r"\{.*\}", reply, re.S).group(0))


def judge_call(judge_llm, page, user, tries=3):
    for attempt in range(tries):
        reply = judge_llm.chat([("user", user)], image=ROOT / "pages" / page["file"], system=prompts.JUDGE_SYSTEM)
        try:
            return parse_json(reply)["scores"]
        except (AttributeError, json.JSONDecodeError, KeyError):
            if attempt == tries - 1:
                raise


def judge_one(judge_llm, page, output, facts=None):
    """Fact/age check of a single narration by the judge model. Returns its score dict.
    facts: what to check against. v1 used our hand labels (page["key_facts"]); v2 passes the
    model's own page reading instead, because the app has no labels for a parent's photo."""
    narration = metrics.clean(metrics.extract_narration(output))
    facts = facts if facts is not None else "; ".join(page["key_facts"])
    user = prompts.JUDGE_USER.format(facts=facts, candidates=f"[cand_1]\n{narration}")
    return judge_call(judge_llm, page, user)["cand_1"]


def quality(m, j):
    """Higher is better: passing readability first, then no factual errors, then judge accuracy."""
    return (int(m["passes"]), -len(j.get("errors") or []) if j else 0, j.get("accuracy", 0) if j else 0)


def run_loop(llm, page, first_output, judge_llm=None, system=None, first_user=None, facts=None):
    """Generate -> score -> rewrite, up to MAX_REWRITES times.

    Two checks: the readability metrics, and (if judge_llm is given) a fact check against the page.
    A rewrite is kept only if it scores better than the current version; the pilot showed a
    rewrite can fix one error and introduce another.
    """
    img = ROOT / "pages" / page["file"]
    system = system or prompts.STRUCTURED_SYSTEM
    first_user = first_user or prompts.STRUCTURED_USER
    current = first_output
    m = metrics.score(current, page["answer_numbers"])
    j = judge_one(judge_llm, page, current, facts) if judge_llm else None
    history = [{"round": 0, "output": current, "metrics": m, "judge": j, "kept": True}]
    for round_ in range(1, MAX_REWRITES + 1):
        errors = (j or {}).get("errors") or []
        if m["passes"] and not errors:
            break
        if not m["passes"]:
            user = prompts.REWRITE_USER.format(feedback=metrics.feedback(current, m), previous=current)
        else:
            user = prompts.REWRITE_FACTS_USER.format(errors="\n".join("- " + e for e in errors),
                                                     facts=facts or "; ".join(page["key_facts"]), previous=current)
        cand = llm.chat([("user", first_user), ("assistant", current), ("user", user)],
                        image=img, system=system)
        cm = metrics.score(cand, page["answer_numbers"])
        cj = judge_one(judge_llm, page, cand, facts) if judge_llm else None
        better = quality(cm, cj) > quality(m, j)
        history.append({"round": round_, "output": cand, "metrics": cm, "judge": cj, "kept": better})
        if not better:
            break
        current, m, j = cand, cm, cj
    return current, history


def generate(args):
    from llm import LLM
    out = Path(args.out)
    # Separate clients per role so token use (cost) can be reported per condition.
    # v2 outputs (page reading, storyboard with visuals and self-check) are long: allow 4000 tokens
    llm = {c: LLM(args.provider, args.model, max_tokens=4000 if c in ("READ", "S2", "SL2") else 2000)
           for c in ["B0", "B1", "S", "SL", "READ", "S2", "SL2"]}
    judge_llm = LLM(args.provider, args.judge_model, temperature=0, max_tokens=3000) if args.judge_model else None

    def save(cond, pid, text):
        d = out / "raw" / cond
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{pid}.txt").write_text(text)

    def one_page(page):
        # --image-dir photo|hard: generate from a simulated phone photo; judging still uses the clean page
        img = ROOT / "pages" / (args.image_dir or "") / page["file"]
        if "B0" in args.conditions:
            save("B0", page["id"], llm["B0"].chat([("user", prompts.BASELINE_NAIVE)], image=img))
        if "B1" in args.conditions:
            save("B1", page["id"], llm["B1"].chat([("user", prompts.BASELINE_AGE)], image=img))
        if "S" in args.conditions or "SL" in args.conditions:
            s = llm["S"].chat([("user", prompts.STRUCTURED_USER)], image=img, system=prompts.STRUCTURED_SYSTEM)
            save("S", page["id"], s)
            if "SL" in args.conditions:
                final, hist = run_loop(llm["SL"], page, s, judge_llm)
                save("SL", page["id"], final)
                (out / "loop").mkdir(parents=True, exist_ok=True)
                (out / "loop" / f"{page['id']}.json").write_text(json.dumps(hist, indent=2))
        if "S2" in args.conditions or "SL2" in args.conditions:
            # v2: read the page first (no labels), then write with full context
            reading = llm["READ"].chat([("user", prompts.PAGE_READER_USER)], image=img,
                                       system=prompts.PAGE_READER_SYSTEM)
            save("READ", page["id"], reading)
            try:
                reading_json = json.dumps(parse_json(reading), indent=1)
            except (AttributeError, json.JSONDecodeError):
                reading_json = reading
            writer_user = prompts.WRITER_USER.format(grade=page["grade"], age=prompts.GRADE_AGE.get(page["grade"], "5 to 8"),
                                                     page_reading=reading_json)
            s2 = llm["S2"].chat([("user", writer_user)], image=img, system=prompts.WRITER_SYSTEM)
            save("S2", page["id"], s2)
            if "SL2" in args.conditions:
                final, hist = run_loop(llm["SL2"], page, s2, judge_llm, system=prompts.WRITER_SYSTEM,
                                       first_user=writer_user, facts="Page reading (made by a model, may contain mistakes; "
                                       "trust the image if they disagree): " + reading_json)
                save("SL2", page["id"], final)
                (out / "loop2").mkdir(parents=True, exist_ok=True)
                (out / "loop2" / f"{page['id']}.json").write_text(json.dumps(hist, indent=2))
        print(f"[{page['id']}] generated", flush=True)

    pages = select_pages(args)
    with ThreadPoolExecutor(args.workers) as ex:
        list(ex.map(one_page, pages))
    usage = {f"generate_{c}": l.usage for c, l in llm.items() if l.usage["calls"]}
    if judge_llm:
        usage["SL_fact_check"] = judge_llm.usage
    save_usage(out, args, usage, len(pages))


def save_usage(out, args, usage, n_pages):
    f = out / "usage.json"
    data = json.loads(f.read_text()) if f.exists() else {}
    for k, v in usage.items():  # accumulate, so resumed runs add up
        old = data.get(k, {"calls": 0, "input_tokens": 0, "output_tokens": 0, "pages": 0})
        data[k] = {x: old[x] + v[x] for x in ("calls", "input_tokens", "output_tokens")}
        data[k].update(model=args.judge_model if k == "SL_fact_check" else args.model, pages=old["pages"] + n_pages)
    f.write_text(json.dumps(data, indent=2))


def aggregate(runs):
    """Average the judge's numeric scores; count an error only if most judge runs found one."""
    agg = {}
    for c in runs[0]:
        vals = [r[c] for r in runs if c in r]
        a = {k: round(st.mean(v[k] for v in vals), 2) for k in JUDGE_KEYS}
        flagged = [v.get("errors") or [] for v in vals]
        votes = sum(1 for e in flagged if e)
        a["error_votes"] = f"{votes}/{len(vals)}"
        a["errors"] = max(flagged, key=len) if votes * 2 > len(vals) else []
        agg[c] = a
    return agg


def judge(args):
    """Blind judging: candidates for a page are shuffled and given neutral ids, repeated --repeats times."""
    from llm import LLM
    out = Path(args.out)
    llm = LLM(args.provider, args.model, temperature=0, max_tokens=4000)
    (out / "judge").mkdir(parents=True, exist_ok=True)

    def one_page(page):
        if (out / "judge" / f"{page['id']}.json").exists():  # resume: already judged
            return
        done.append(page["id"])
        conds = [c for c in args.conditions if (out / "raw" / c / f"{page['id']}.txt").exists()]
        if not conds:
            return
        runs, keys = [], []
        for r in range(args.repeats):
            order = conds[:]
            random.Random(f"{page['id']}-{r}").shuffle(order)
            key = {f"cand_{i + 1}": c for i, c in enumerate(order)}
            blocks = [f"[{cid}]\n" + metrics.clean(metrics.extract_narration(
                (out / "raw" / c / f"{page['id']}.txt").read_text())) for cid, c in key.items()]
            user = prompts.JUDGE_USER.format(facts="; ".join(page["key_facts"]), candidates="\n\n".join(blocks))
            scores = judge_call(llm, page, user)
            runs.append({key[cid]: v for cid, v in scores.items() if cid in key})
            keys.append(key)
        (out / "judge" / f"{page['id']}.json").write_text(
            json.dumps({"keys": keys, "runs": runs, "scores": aggregate(runs)}, indent=2))
        print(f"[{page['id']}] judged x{args.repeats}", flush=True)

    pages, done = select_pages(args), []
    try:
        with ThreadPoolExecutor(args.workers) as ex:
            list(ex.map(one_page, pages))
    finally:
        save_usage(out, args, {"judge": llm.usage}, len(done))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["generate", "judge"])
    ap.add_argument("--provider", default="anthropic")
    ap.add_argument("--model", required=True)
    ap.add_argument("--judge-model", help="model used for the fact check inside the SL loop")
    ap.add_argument("--conditions", nargs="+", default=["B0", "B1", "S", "SL", "S2", "SL2"])
    ap.add_argument("--pages", nargs="*")
    ap.add_argument("--set", help="only pages from this set (rendered, real-IM, engageny)")
    ap.add_argument("--image-dir", default="", help="subfolder of pages/ with photo-like variants (photo, hard)")
    ap.add_argument("--out", default=str(ROOT / "results"))
    ap.add_argument("--repeats", type=int, default=3, help="judge runs per page")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    generate(a) if a.command == "generate" else judge(a)
