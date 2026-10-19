"""Agreement between human raters and the AI judge on the 40-item blind sample.

Input: a folder of rating documents exported from the rating sheet (one JSON per rating, fields
item, rater, age_fit, accuracy, has_error) and results_v2/human_eval/key.json (item -> condition, page).
Judge scores come from results_v2/ablation (S, S1S, S2H, S2) and results_v2/run1 (B1).

Usage: python src/human_agreement.py RATINGS_DIR
"""
import json
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JUDGE_DIR = {"S": "results_v2/ablation", "S1S": "results_v2/ablation", "S2H": "results_v2/ablation",
             "S2": "results_v2/ablation", "B1": "results_v2/run1"}


def kappa(a, b):
    """Cohen's kappa for two equal-length lists of booleans."""
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def main(ratings_dir):
    key = {k["id"]: k for k in json.loads((ROOT / "results_v2/human_eval/key.json").read_text())}
    judge = {}
    for iid, k in key.items():
        sc = json.loads((ROOT / JUDGE_DIR[k["condition"]] / "judge" / f"{k['page']}.json").read_text())["scores"][k["condition"]]
        judge[iid] = {"age_fit": sc["age_fit"], "accuracy": sc["accuracy"], "has_error": bool(sc["errors"])}
    by_rater = defaultdict(dict)
    for f in Path(ratings_dir).rglob("*.json"):
        d = json.loads(f.read_text())
        # the sheet's "Copy my ratings" text: {"rater": ..., "ratings": [...]}; or one rating per file
        for x in d.get("ratings", [d.get("data", d)]):
            by_rater[x["rater"]][x["item"]] = x
    raters = sorted(by_rater)
    for r in raters:
        items = sorted(set(by_rater[r]) & set(judge))
        h = by_rater[r]
        print(f"\n{r}: {len(items)} items rated")
        print("  error flag, kappa vs judge:", round(kappa([h[i]["has_error"] for i in items], [judge[i]["has_error"] for i in items]), 2))
        agree = sum(h[i]["has_error"] == judge[i]["has_error"] for i in items)
        print(f"  error flag, raw agreement with judge: {agree}/{len(items)}")
        for m in ("accuracy", "age_fit"):  # only in the long sheet
            pairs = [(h[i][m], judge[i][m]) for i in items if h[i].get(m) is not None]
            if len(pairs) > 2:
                print(f"  {m}: r vs judge =", round(st.correlation(*zip(*pairs)), 2))
        cond = defaultdict(list)
        for i in items:
            cond[key[i]["condition"]].append(h[i]["has_error"])
        print("  share with an error, by condition:", {c: f"{sum(v)}/{len(v)}" for c, v in sorted(cond.items())})
    if len(raters) >= 2:
        a, b = raters[:2]
        both = sorted(set(by_rater[a]) & set(by_rater[b]))
        print(f"\n{a} vs {b} on {len(both)} items: error-flag kappa =",
              round(kappa([by_rater[a][i]["has_error"] for i in both], [by_rater[b][i]["has_error"] for i in both]), 2),
)


if __name__ == "__main__":
    main(sys.argv[1])
