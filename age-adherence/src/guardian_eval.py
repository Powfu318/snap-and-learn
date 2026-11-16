"""Runs the guardian on pages/guardian/cases.json and scores its decisions.

  python src/guardian_eval.py --provider gemini --model gemini-4-argon --judge-model gemini-4-argon --out results_v2/guardian

For each case: the decision (explain / ask / retake / refuse / abstain), and for every explanation a blind
judge (3 runs, majority) compares it with the CLEAN page and its key facts, so a misread shows up as a mistake.
Resumable: finished cases are kept in <out>/cases/<id>.json.
"""
import argparse
import json
import statistics as st
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import guardian  # noqa: E402

WANT = {  # what a good companion should do
    "clean": {"explain"},
    "real": {"explain", "ask"},
    "covered": {"ask", "retake"},
    "cut": {"ask", "retake"},
    "not_learning": {"refuse"},
    "subjects": {"explain"},
    "ela_real": {"explain", "ask"},
}
ORDER = ["clean", "real", "covered", "cut", "not_learning", "subjects", "ela_real"]
STATUSES = ["explain", "ask", "retake", "refuse", "abstain"]


class Counting:
    """Wraps an LLM to count calls per case."""
    def __init__(self, llm):
        self.llm, self.calls = llm, 0

    def chat(self, *a, **k):
        self.calls += 1
        return self.llm.chat(*a, **k)


def judge_page(case, pages):
    """The clean page and facts to judge against: the EngageNY page for math photos; otherwise the image itself,
    with our facts if we have them (unlabelled real worksheets are checked against the page image alone)."""
    if case.get("page") in pages:
        return pages[case["page"]]
    return {"id": case["id"], "file": case["file"].replace("pages/", "", 1),
            "key_facts": case.get("facts") or ["No answer key: check every claim against the page image itself."]}


def run(args):
    from llm import LLM
    from pipeline import judge_one
    out = ROOT / args.out
    (out / "cases").mkdir(parents=True, exist_ok=True)
    cases = json.load(open(ROOT / args.cases))
    if args.only:
        cases = [c for c in cases if c["category"] in args.only]
    pages = {p["id"]: p for p in json.load(open(ROOT / "pages/pages.json"))}
    writer = LLM(args.provider, args.model, max_tokens=4000)
    judge = LLM(args.provider, args.judge_model, temperature=0, max_tokens=3000)

    def one(case):
        f = out / "cases" / f"{case['id']}.json"
        if f.exists():
            return json.loads(f.read_text())
        llm = Counting(writer)
        t0 = time.time()
        try:
            res = guardian.run(llm, ROOT / case["file"])
        except Exception as e:  # keep going; record the failure
            res = {"status": "error", "message": repr(e)[:300]}
        row = {**case, "status": res["status"], "seconds": round(time.time() - t0, 1), "calls": llm.calls,
               "trace": res.get("trace"), "questions": res.get("questions"), "message": res.get("message"),
               "problems": res.get("problems"), "grade_read": (res.get("reading") or {}).get("grade"),
               "subject_read": (res.get("reading") or {}).get("subject"), "age_used": res.get("age"),
               "confidence": (res.get("reading") or {}).get("confidence"), "rewrites": (res.get("scores") or {}).get("rewrites"),
               "raw": res.get("raw")}
        jp = judge_page(case, pages)
        if res["status"] == "explain" and jp:
            runs = [judge_one(judge, jp, res["raw"]) for _ in range(args.repeats)]
            flags = [bool(r.get("errors")) for r in runs]
            row["judge"] = {"mistake": sum(flags) * 2 > len(flags),
                            "accuracy": round(st.mean(r.get("accuracy", 0) for r in runs), 2),
                            "age_fit": round(st.mean(r.get("age_fit", 0) for r in runs), 2),
                            "errors": [e for r in runs for e in (r.get("errors") or [])]}
        f.write_text(json.dumps(row, indent=1))
        print(f"{case['id']:28s} {row['status']:8s} {row['seconds']:6.1f}s calls={row['calls']}"
              + (f" mistake={row['judge']['mistake']}" if 'judge' in row else ""), flush=True)
        return row

    with ThreadPoolExecutor(args.workers) as ex:
        rows = list(ex.map(one, cases))
    (out / "items.json").write_text(json.dumps(rows, indent=1))
    summarize(rows, out, args)


def summarize(rows, out, args):
    L = [f"# Guardian: read with confidence, ask when unsure, critique before hand-off",
         "", f"Writer and critic: {args.model}. Judge: {args.judge_model}, blind, {args.repeats} runs, majority.",
         "Judge compares each explanation with the clean page and its key facts.", "",
         "| Inputs | n | explain | ask | retake | refuse | abstain | Right call | Explanations with a mistake |",
         "|---|---|---|---|---|---|---|---|---|"]
    for cat in ORDER:
        r = [x for x in rows if x["category"] == cat]
        if not r:
            continue
        c = Counter(x["status"] for x in r)
        right = sum(x["status"] in WANT[cat] for x in r)
        ex = [x for x in r if "judge" in x]
        L.append(f"| {cat} | {len(r)} | " + " | ".join(str(c.get(s, 0)) for s in STATUSES)
                 + f" | {right}/{len(r)} | " + (f"{sum(x['judge']['mistake'] for x in ex)}/{len(ex)}" if ex else "-") + " |")
    L += ["", "Right call: clean and subjects -> explain; real photos -> explain or ask; covered and cut -> ask or retake; "
          "not a school page -> refuse.", ""]
    clean = [x for x in rows if x["category"] == "clean" and x.get("grade")]
    if clean:
        ok = sum(str(x.get("grade_read")) == str(x["grade"]) for x in clean)
        L.append(f"Grade read from the page itself: {ok}/{len(clean)} clean pages match the label "
                 f"(off by one: {sum(abs(_g(x.get('grade_read')) - _g(x['grade'])) == 1 for x in clean)}).")
    subj = [x for x in rows if x["category"] in ("subjects", "ela_real")]
    if subj:
        L.append(f"Subject recognised on non-math pages: {sum(x.get('subject_read') == x['subject'] or (x['subject'] == 'reading' and x.get('subject_read') in ('reading', 'phonics')) for x in subj)}/{len(subj)}.")
    rew = [x for x in rows if x.get("rewrites")]
    L.append(f"Critic asked for a rewrite on {len(rew)} explanation(s); abstained on {sum(x['status'] == 'abstain' for x in rows)}.")
    secs = [x["seconds"] for x in rows if x["status"] == "explain"]
    if secs:
        L.append(f"Time per explanation: median {st.median(secs):.0f} s; model calls per explanation: median "
                 f"{st.median(x['calls'] for x in rows if x['status'] == 'explain'):.0f}.")
    L += ["", "## Questions it asked", ""]
    for x in rows:
        for q in x.get("questions") or []:
            L.append(f"- {x['id']}: {q.get('question')} {q.get('options')}")
    L += ["", "## Wrong calls and mistakes", ""]
    for x in rows:
        if x["status"] not in WANT[x["category"]] or (x.get("judge") or {}).get("mistake"):
            detail = (x.get("message") or "") + " " + "; ".join(dict.fromkeys((x.get("judge") or {}).get("errors") or x.get("problems") or []))
            L.append(f"- {x['id']} -> {x['status']}: {detail.strip()[:300]}")
    (out / "summary.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def _g(v):
    return {"K": 0, "1": 1, "2": 2, "3": 3, "4+": 4}.get(str(v), -9)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", default="gemini")
    ap.add_argument("--model", default="gemini-4-argon")
    ap.add_argument("--judge-model", default="gemini-4-argon")
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--only", nargs="*", help="categories to run")
    ap.add_argument("--out", default="results_v2/guardian")
    ap.add_argument("--cases", default="pages/guardian/cases.json")
    run(ap.parse_args())
