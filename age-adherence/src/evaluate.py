"""Aggregate metrics and judge scores per condition; write CSVs, a markdown summary and a chart."""
import argparse
import csv
import json
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import metrics  # noqa: E402

PAGES = json.loads((ROOT / "pages" / "pages.json").read_text())
OUT = ROOT / "results"
CONDS = ["B0", "B1", "S", "S1S", "S1S_photo", "S1S_hard", "SL", "S2H", "S2", "SL2"]
NAMES = {"B0": "Naive prompt", "B1": "Age-told prompt", "S": "Structured prompt", "SL": "Structured + rewrite loop",
         "S2": "Context-rich v2", "SL2": "Context-rich v2 + loop",
         "S1S": "v1 prompt on Sonnet 5.5", "S2H": "v2 prompt on Haiku 4.5",
         "S1S_photo": "Sonnet 5.5, phone photo", "S1S_hard": "Sonnet 5.5, hard photo"}
READ = ["fk_grade", "reading_ease", "gunning_fog", "dale_chall", "spache"]
EXTRA = ["words", "avg_sentence_len", "max_sentence_len", "pct_3plus_syllable", "pct_unfamiliar"]
JUDGE_KEYS = ["age_fit", "accuracy", "focus", "engagement"]


def main(run_dirs, page_set=None):
    rows = []
    for run in run_dirs:
      for p in PAGES:
        if page_set and p.get("set") != page_set:
            continue
        jfile = run / "judge" / f"{p['id']}.json"
        jscores = json.loads(jfile.read_text())["scores"] if jfile.exists() else {}
        for c in CONDS:
            f = run / "raw" / c / f"{p['id']}.txt"
            if not f.exists():
                continue
            m = metrics.score(f.read_text(), p["answer_numbers"])
            row = {"run": f"{run.parent.name}/{run.name}", "page": p["id"], "set": p.get("set"), "grade": p["grade"], "condition": c, **m}
            for k in JUDGE_KEYS:
                row[k] = jscores.get(c, {}).get(k)
            row["judge_errors"] = len(jscores.get(c, {}).get("errors", []) or []) if c in jscores else None
            rows.append(row)
    OUT.mkdir(parents=True, exist_ok=True)

    with open(OUT / "per_item.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    summary = summarize(rows)
    write_summary(summary, OUT / "summary", rows)
    for g in sorted({r["set"] for r in rows}):
        sub = [r for r in rows if r["set"] == g]
        if len(sub) < len(rows):
            write_summary(summarize(sub), OUT / f"summary_{g}", sub, chart_too=False)
    cost_table(run_dirs)


def summarize(rows):
    items = {(r["run"], r["page"]) for r in rows}
    summary = []
    for c in CONDS:
        rs = [r for r in rows if r["condition"] == c]
        if len(rs) < len(items):  # only compare conditions run on every page
            continue
        s = {"condition": c, "name": NAMES[c], "n": len(rs)}
        for k in READ + EXTRA:
            vals = [r[k] for r in rs]
            s[k] = round(st.mean(vals), 2)
            s[k + "_sd"] = round(st.stdev(vals), 2) if len(vals) > 1 else 0
        s["pass_rate"] = round(100 * sum(r["passes"] for r in rs) / len(rs))
        s["answer_rate"] = round(100 * sum(r["answer_mentioned"] for r in rs) / len(rs))
        for k in JUDGE_KEYS:
            vals = [r[k] for r in rs if r[k] is not None]
            s[k] = round(st.mean(vals), 2) if vals else None
        errs = [r["judge_errors"] for r in rs if r["judge_errors"] is not None]
        s["items_with_errors"] = sum(1 for e in errs if e > 0) if errs else None
        summary.append(s)
    return summary


def write_summary(summary, stem, rows, chart_too=True):
    with open(f"{stem}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(summary[0].keys()))
        w.writeheader()
        w.writerows(summary)

    lines = ["| Metric | " + " | ".join(s["name"] for s in summary) + " |",
             "|---|" + "---|" * len(summary)]
    label = {"fk_grade": "Flesch-Kincaid grade (lower = easier)", "reading_ease": "Flesch Reading Ease (higher = easier)",
             "gunning_fog": "Gunning Fog (lower = easier)", "dale_chall": "Dale-Chall (lower = easier)",
             "spache": "Spache grade (lower = easier)", "words": "Words", "avg_sentence_len": "Avg sentence length",
             "pct_unfamiliar": "% unfamiliar words", "pass_rate": "% passing all thresholds",
             "answer_rate": "% mentioning the page's answer", "age_fit": "Judge: age fit (1-5)",
             "accuracy": "Judge: accuracy (1-5)", "focus": "Judge: focus (1-5)", "engagement": "Judge: engagement (1-5)",
             "items_with_errors": f"Items with factual errors (of {summary[0]['n']})"}
    for k, lab in label.items():
        cells = []
        for s in summary:
            v = s.get(k)
            cells.append("-" if v is None else (f"{v} ± {s[k + '_sd']}" if k + "_sd" in s else str(v)))
        lines.append(f"| {lab} | " + " | ".join(cells) + " |")
    Path(f"{stem}.md").write_text("\n".join(lines) + "\n")
    print(f"\n## {Path(stem).name}\n" + "\n".join(lines))
    if chart_too:
        chart(summary, rows)


# USD per million tokens (input, output); edit to match current provider pricing.
PRICES = {"claude-haiku-4-5": (1.0, 5.0), "claude-sonnet-5-5": (3.0, 15.0),  # Sonnet 5.5 price assumed
          "claude-opus-5-5": (5.0, 25.0)}  # assumed; check current pricing


def cost_table(run_dirs):
    """Token use and estimated cost per explanation for each condition, from <run>/usage.json."""
    tot = {}
    for run in run_dirs:
        f = run / "usage.json"
        if not f.exists():
            continue
        for k, v in json.loads(f.read_text()).items():
            t = tot.setdefault(k, {"calls": 0, "input_tokens": 0, "output_tokens": 0, "pages": 0, "model": v["model"]})
            for x in ("calls", "input_tokens", "output_tokens", "pages"):
                t[x] += v[x]
    if not tot:
        return
    def usd(t):
        pi, po = PRICES.get(t["model"], (0, 0))
        return (t["input_tokens"] * pi + t["output_tokens"] * po) / 1e6
    lines = ["| Step | Model | Calls | Input tokens / page | Output tokens / page | Est. USD / page |", "|---|---|---|---|---|---|"]
    for k, t in tot.items():
        n = max(t["pages"], 1)
        lines.append(f"| {k} | {t['model']} | {t['calls']} | {t['input_tokens'] // n} | {t['output_tokens'] // n} | {usd(t) / n:.4f} |")
    s_cost = usd(tot["generate_S"]) / tot["generate_S"]["pages"] if "generate_S" in tot else 0
    if "generate_SL" in tot:
        sl = s_cost + (usd(tot["generate_SL"]) + usd(tot.get("SL_fact_check", {"input_tokens": 0, "output_tokens": 0, "model": ""}))) / tot["generate_SL"]["pages"]
        lines.append(f"\nStructured prompt (S): ${s_cost:.4f} per explanation. Structured + loop (SL, includes S and the fact checks): ${sl:.4f} per explanation.")
    if "generate_S2" in tot:
        n = tot["generate_S2"]["pages"]
        v2 = (usd(tot.get("generate_READ", tot["generate_S2"])) + usd(tot["generate_S2"])) / n
        lines.append(f"Context-rich v2 (S2 = page reader + writer): ${v2:.4f} per explanation.")
    (OUT / "cost.md").write_text("\n".join(lines) + "\n")
    print("\n## cost\n" + "\n".join(lines))


def chart(summary, rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    conds = [s["condition"] for s in summary]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), dpi=150)
    for ax, key, title in [(axes[0], "spache", "Spache grade level"), (axes[1], "fk_grade", "Flesch-Kincaid grade")]:
        data = [[r[key] for r in rows if r["condition"] == c] for c in conds]
        ax.boxplot(data, tick_labels=[NAMES[c].replace(" + ", "\n+ ").replace(" prompt", "\nprompt") for c in conds])
        th = metrics.THRESHOLDS["spache" if key == "spache" else "fk_grade"]
        ax.axhline(th, color="#c0392b", ls="--", lw=1)
        ax.text(0.55, th, " K-2 target", color="#c0392b", va="bottom", fontsize=8)
        ax.set_title(title + " per explanation (lower = easier)", fontsize=10)
        ax.tick_params(labelsize=8)
        ax.grid(axis="y", alpha=.3)
    fig.tight_layout()
    fig.savefig(OUT / "readability_by_condition.png")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="*", help="result folders (default: results)")
    ap.add_argument("--set", help="only pages from this set (rendered, real-IM, engageny)")
    ap.add_argument("--out", help="where to write the summary (default: the run folder, or the parent of several)")
    a = ap.parse_args()
    runs = [Path(r) for r in a.runs] or [ROOT / "results"]
    OUT = Path(a.out) if a.out else (runs[0] if len(runs) == 1 else runs[0].parent)
    main(runs, a.set)
