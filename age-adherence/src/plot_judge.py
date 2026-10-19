"""Bar chart of judge scores and error rate per condition, from an evaluate.py summary.csv."""
import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = Path(sys.argv[1])
rows = list(csv.DictReader(open(d / "summary.csv")))
names = [r["name"].replace(" + ", "\n+ ").replace(" prompt", "\nprompt") for r in rows]
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), dpi=150)
keys = [("age_fit", "Age fit"), ("accuracy", "Accuracy"), ("focus", "Focus"), ("engagement", "Engagement")]
w = 0.2
for i, (k, lab) in enumerate(keys):
    axes[0].bar([x + (i - 1.5) * w for x in range(len(rows))], [float(r[k]) for r in rows], w, label=lab)
axes[0].set_xticks(range(len(rows)), names, fontsize=8)
axes[0].set_ylim(0, 5.3)
axes[0].set_title("Blind judge scores (1-5, higher = better)", fontsize=10)
axes[0].legend(fontsize=7, ncol=4, loc="upper left")
axes[0].grid(axis="y", alpha=.3)
pct = [100 * int(r["items_with_errors"]) / int(r["n"]) for r in rows]
bars = axes[1].bar(range(len(rows)), pct, color=["#999", "#999", "#5b8def", "#1f4fbf"])
for b, v in zip(bars, pct):
    axes[1].text(b.get_x() + b.get_width() / 2, v + 1, f"{v:.0f}%", ha="center", fontsize=8)
axes[1].set_xticks(range(len(rows)), names, fontsize=8)
axes[1].set_ylim(0, 100)
axes[1].set_title(f"Explanations with a factual error (n = {rows[0]['n']} each)", fontsize=10)
axes[1].grid(axis="y", alpha=.3)
fig.tight_layout()
fig.savefig(d / "judge_by_condition.png")
