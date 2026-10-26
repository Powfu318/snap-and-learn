"""Age-adaptive test: explain the same page for a 5-, 7- and 9-year-old and check the scores follow the age.

For every page and target age: generate with prompts.age_system(age), then score with the same
readability metrics and the rule-based math check. If the prompt really adapts, grade-level formulas
and sentence length should rise with the target age on (almost) every page, while the math stays correct.

Usage:
  python src/age_adaptive.py --provider gemini --model gemini-3.8-flash --n-pages 12 --out results_v2/age_adaptive
"""
import argparse
import json
import statistics as st
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import math_check
import metrics
import prompts
from llm import LLM

ROOT = Path(__file__).resolve().parent.parent
AGES = (5, 7, 9)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", default="gemini")
    ap.add_argument("--model", default="gemini-3.8-flash")
    ap.add_argument("--n-pages", type=int, default=12)
    ap.add_argument("--image-dir", default="", help="'' for clean pages, or photo / hard")
    ap.add_argument("--out", default="results_v2/age_adaptive")
    a = ap.parse_args()

    pages = [p for p in json.loads((ROOT / "pages/pages.json").read_text()) if p["set"] == "engageny"]
    step = max(1, len(pages) // a.n_pages)
    pages = pages[::step][: a.n_pages]          # spread across grades and lessons
    out = ROOT / a.out
    (out / "raw").mkdir(parents=True, exist_ok=True)
    llm = LLM(a.provider, a.model, max_tokens=3000)

    def run(job):
        page, age = job
        f = out / "raw" / f"{page['id']}_age{age}.txt"
        if not f.exists():
            img = ROOT / "pages" / a.image_dir / page["file"] if a.image_dir else ROOT / "pages" / page["file"]
            f.write_text(llm.chat([("user", prompts.STRUCTURED_USER)], image=img, system=prompts.age_system(age)))
        raw = f.read_text()
        m = metrics.score(raw, page["answer_numbers"])
        false = [c for c, ok in math_check.claims(metrics.extract_narration(raw)) if not ok]
        return {"page": page["id"], "grade": page["grade"], "age": age, "fk_grade": m["fk_grade"],
                "spache": m["spache"], "dale_chall": m["dale_chall"], "words": m["words"],
                "avg_sentence_len": m["avg_sentence_len"], "max_sentence_len": m["max_sentence_len"],
                "answer_mentioned": m["answer_mentioned"], "false_sums": len(false)}

    jobs = [(p, age) for p in pages for age in AGES]
    with ThreadPoolExecutor(6) as ex:
        rows = list(ex.map(run, jobs))
    (out / "items.json").write_text(json.dumps(rows, indent=1))
    (out / "usage.json").write_text(json.dumps({"model": a.model, **llm.usage}, indent=1))

    metrics_shown = [("fk_grade", "Flesch-Kincaid grade"), ("spache", "Spache grade"),
                     ("avg_sentence_len", "Average sentence (words)"), ("max_sentence_len", "Longest sentence (words)"),
                     ("words", "Words")]
    lines = [f"# Age-adaptive test ({a.model}, {len(pages)} EngageNY pages × ages {', '.join(map(str, AGES))})", "",
             "| Measure | " + " | ".join(f"Age {g}" for g in AGES) + " | Pages where it rises 5 → 7 → 9 |",
             "|---|" + "---|" * (len(AGES) + 1)]
    by = {(r["page"], r["age"]): r for r in rows}
    for key, name in metrics_shown:
        means = [round(st.mean(r[key] for r in rows if r["age"] == g), 2) for g in AGES]
        rising = sum(by[(p["id"], 5)][key] < by[(p["id"], 7)][key] < by[(p["id"], 9)][key] for p in pages)
        lines.append(f"| {name} | " + " | ".join(map(str, means)) + f" | {rising} / {len(pages)} |")
    for g in AGES:
        d = [r for r in rows if r["age"] == g]
        lines.append(f"\nAge {g}: answer stated in {sum(r['answer_mentioned'] for r in d)}/{len(d)}, "
                     f"explanations with a false sum: {sum(r['false_sums'] > 0 for r in d)}/{len(d)}.")
    lines.append(f"\nTokens: {llm.usage}")
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
