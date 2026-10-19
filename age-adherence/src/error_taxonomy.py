"""Classify every judge-flagged error into a fixed set of categories and count by condition.

Uses the aggregated (majority) errors in <run>/judge/<page>.json. One model call per batch of 40
errors; the classifier sees only the error text.

Usage: python src/error_taxonomy.py --model claude-sonnet-5-5 RUN... --out results_v2/taxonomy
"""
import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

CATEGORIES = {
    "miscount": "says the wrong number of pictured objects",
    "wrong_object": "names an object wrongly (shells called leaves, dogs called squirrels)",
    "arithmetic": "states a false sum, difference or number fact",
    "misread_task": "describes a problem, number, picture or instruction that is not what the page shows",
    "strategy": "does not use, or contradicts, the method the page teaches (make 10 first, number bond...)",
    "omission": "leaves out the answer or an important part of the page",
    "spoken_format": "not a fact error: teacher language, symbols or formatting that sound wrong read aloud",
    "other": "anything else",
}

SYSTEM = ("You sort error notes written by a teacher who reviewed explanations of K-2 math worksheet pages. "
          "Give each note exactly one category from this list (pick the most specific one):\n" +
          "\n".join(f"- {k}: {v}" for k, v in CATEGORIES.items()) +
          '\nReturn ONLY JSON: {"labels": {"<note id>": "<category>"}}')


def collect(run_dirs):
    items = []
    for run in run_dirs:
        for f in sorted((run / "judge").glob("*.json")):
            for cond, sc in json.loads(f.read_text())["scores"].items():
                for e in sc.get("errors") or []:
                    items.append({"run": f"{run.parent.name}/{run.name}", "page": f.stem, "condition": cond, "error": e})
    return items


def classify(items, model):
    from llm import LLM
    llm = LLM("anthropic", model, max_tokens=3000)
    for i in range(0, len(items), 40):
        batch = items[i:i + 40]
        notes = "\n".join(f"[{i + k}] {it['error']}" for k, it in enumerate(batch))
        reply = llm.chat([("user", notes)], system=SYSTEM)
        labels = json.loads(re.search(r"\{.*\}", reply, re.S).group(0))["labels"]
        for k, it in enumerate(batch):
            lab = labels.get(str(i + k), "other")
            it["category"] = lab if lab in CATEGORIES else "other"
        print(f"classified {min(i + 40, len(items))}/{len(items)}", flush=True)
    return items, llm.usage


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--model", default="claude-sonnet-5-5")
    ap.add_argument("--out", default=str(ROOT / "results_v2" / "taxonomy"))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    items, usage = classify(collect([Path(r) for r in a.runs]), a.model)
    with open(out / "errors_classified.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["run", "page", "condition", "category", "error"])
        w.writeheader()
        w.writerows(items)
    by = defaultdict(Counter)
    for it in items:
        by[(it["run"].split("/")[0], it["condition"])][it["category"]] += 1
    cats = list(CATEGORIES)
    lines = ["| Results | Condition | " + " | ".join(cats) + " | total |", "|---|---|" + "---|" * (len(cats) + 1)]
    for (res, c), cnt in sorted(by.items()):
        lines.append(f"| {res} | {c} | " + " | ".join(str(cnt[k]) for k in cats) + f" | {sum(cnt.values())} |")
    (out / "taxonomy_summary.md").write_text("\n".join(lines) + "\n")
    (out / "usage.json").write_text(json.dumps(usage))
    print("\n".join(lines))
