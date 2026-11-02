"""Real phone photos -> Gemini storyboard -> math check + blind judge.

Closes the loop on the retake check: does a poor real photo actually cause mistakes,
and would the cut-off (100) have stopped them before the model call?

10 printed EngageNY pages x 3 ways of shooting (pages/real/{normal,casual,poor}/<page>.jpg).
The writer sees the phone photo; the judge always sees the clean page and the page's key facts,
so a misread photo shows up as a factual error.

  python src/real_photos.py --provider gemini --model gemini-4-argon --judge-model gemini-4-argon \
      --repeats 3 --out results_v2/real_photos
Outputs: raw/<level>/<page>.txt, items.json, usage.json, summary.md
"""
import argparse
import json
import statistics as st
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import math_check  # noqa: E402
import metrics  # noqa: E402
import photo_quality  # noqa: E402
import prompts  # noqa: E402
from pipeline import PAGES, judge_one  # noqa: E402

LEVELS = ["normal", "casual", "poor"]
OLD_CUT, NEW_CUT = 12.0, 100.0


def original_sharpness():
    """Sharpness of the full-size originals (results_v2/photo_quality/real_items.csv). Used when it
    exists, so a run on shrunken copies (e.g. a small zip for Colab) keeps the same retake decisions."""
    import csv
    f = ROOT / "results_v2/photo_quality/real_items.csv"
    if not f.exists():
        return {}
    return {(r["level"], r["page"]): float(r["sharpness"]) for r in csv.DictReader(open(f))}


def run(args):
    from llm import LLM
    out = ROOT / args.out
    writer = LLM(args.provider, args.model, max_tokens=2000)
    judge = LLM(args.provider, args.judge_model, temperature=0, max_tokens=3000)
    by_id = {p["id"]: p for p in PAGES}
    sharp = original_sharpness()
    jobs = [(lv, f.stem) for lv in LEVELS for f in sorted((ROOT / "pages/real" / lv).glob("*.jpg"))]

    def one(job):
        level, pid = job
        page, photo = by_id[pid], ROOT / "pages/real" / level / f"{pid}.jpg"
        raw_path = out / "raw" / level / f"{pid}.txt"
        if raw_path.exists():                      # resume after a dropped connection
            text = raw_path.read_text()
        else:
            text = writer.chat([("user", prompts.STRUCTURED_USER)], image=photo, system=prompts.STRUCTURED_SYSTEM)
            raw_path.parent.mkdir(parents=True, exist_ok=True)
            raw_path.write_text(text)
        q = {"sharpness": sharp.get((level, pid)) or photo_quality.measure(photo)["sharpness"]}
        m = metrics.score(text, page["answer_numbers"])
        sums = math_check.claims(metrics.extract_narration(text))
        runs = [judge_one(judge, page, text) for _ in range(args.repeats)]
        flagged = [bool(r.get("errors")) for r in runs]
        return {"level": level, "page": pid, "sharpness": round(q["sharpness"], 1),
                "retake_old": q["sharpness"] < OLD_CUT, "retake_new": q["sharpness"] < NEW_CUT,
                "k2_pass": m["passes"], "answer_stated": m.get("answer_mentioned"),
                "false_sums": [c for c, ok in sums if not ok],
                "accuracy": round(st.mean(r.get("accuracy", 0) for r in runs), 2),
                "age_fit": round(st.mean(r.get("age_fit", 0) for r in runs), 2),
                "mistake": sum(flagged) * 2 > len(flagged),          # majority of judge runs
                "errors": [e for r in runs for e in (r.get("errors") or [])]}

    if args.redo:                                  # re-score only these level/page rows, keep the rest
        old = {(r["level"], r["page"]): r for r in json.loads((out / "items.json").read_text())}
        redo = [tuple(x.split("/")) for x in args.redo]
        with ThreadPoolExecutor(args.workers) as ex:
            for r in ex.map(one, redo):
                old[(r["level"], r["page"])] = r
        rows = [old[j] for j in jobs if j in old]
    else:
        with ThreadPoolExecutor(args.workers) as ex:
            rows = list(ex.map(one, jobs))
    (out / "items.json").write_text(json.dumps(rows, indent=1))
    (out / "usage.json").write_text(json.dumps({"writer": writer.usage, "judge": judge.usage}, indent=1))
    write_summary(rows, out, args)


def write_summary(rows, out, args):
    L = [f"# Real phone photos through the whole lane ({args.model}, judge {args.judge_model}, "
         f"{args.repeats} judge runs, majority rule)", "",
         "| Shooting | Photos | Pages with a mistake | False sums | Accuracy (1-5) | Age fit (1-5) | K-2 rule pass |",
         "|---|---|---|---|---|---|---|"]
    for lv in LEVELS:
        r = [x for x in rows if x["level"] == lv]
        if not r:
            continue
        L.append(f"| {lv} | {len(r)} | {sum(x['mistake'] for x in r)} | {sum(len(x['false_sums']) for x in r)} | "
                 f"{st.mean(x['accuracy'] for x in r):.2f} | {st.mean(x['age_fit'] for x in r):.2f} | "
                 f"{sum(bool(x['k2_pass']) for x in r)}/{len(r)} |")
    poor = [x for x in rows if x["level"] == "poor"]
    if poor:
        caught = [x for x in poor if x["retake_new"]]
        missed = [x for x in poor if not x["retake_new"]]
        L += ["", "## Would the retake check have stopped the mistakes?", "",
              f"- Poor photos with a mistake: {sum(x['mistake'] for x in poor)} / {len(poor)}",
              f"- Cut-off {NEW_CUT:.0f} asks for a retake on {len(caught)}; of those, "
              f"{sum(x['mistake'] for x in caught)} had a mistake (stopped before the model call).",
              f"- It lets {len(missed)} through; of those, {sum(x['mistake'] for x in missed)} had a mistake.",
              f"- Old cut-off {OLD_CUT:.0f} asks for a retake on {sum(x['retake_old'] for x in poor)}."]
    L += ["", "## Mistakes the judge flagged", ""]
    for x in rows:
        if x["mistake"]:
            L.append(f"- {x['level']} {x['page']} (sharpness {x['sharpness']:.0f}): "
                     + "; ".join(dict.fromkeys(x["errors"]))[:300])
    (out / "summary.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", default="gemini")
    ap.add_argument("--model", default="gemini-4-argon")
    ap.add_argument("--judge-model", default="gemini-4-argon")
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--out", default="results_v2/real_photos")
    ap.add_argument("--redo", nargs="*", help="only re-score these rows, e.g. poor/e14 poor/e16")
    run(ap.parse_args())
