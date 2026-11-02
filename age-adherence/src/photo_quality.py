"""Photo-quality gate: decide whether a parent's photo is good enough, or ask for a retake.

Runs before any model call, on CPU, in milliseconds. Checks:
  sharpness   variance of the Laplacian after resizing the photo to 1000 px wide
              (blurry text has few sharp edges, so the variance collapses)
  resolution  shorter side in pixels
Lighting is measured and reported but not used to reject: in our tests it did not
separate usable from unusable photos.

Usage:
  python src/photo_quality.py check PHOTO [PHOTO ...]      # verdict per photo
  python src/photo_quality.py eval --out results_v2/photo_quality
      # scores clean / typical / poor versions of the 28 EngageNY pages and joins
      # them with the round-3 judge results (results_v2/photo)
"""
import argparse
import csv
import json
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
import os
# Two levels, on sharpness = variance of Laplacian at 1000 px width:
# - below HARD_MIN_SHARPNESS: ask for a retake, no model call. 12 separates the simulated poor photos
#   (2-7, which tripled mistakes) from typical ones (19+).
# - below MIN_SHARPNESS: go ahead, but tell the parent a retake may help. 100 flags 6/10 real poor iPhone
#   shots and 0/20 normal or casual ones; Gemini 4 Argon made no mistake on those 6 (results_v2/real_photos),
#   so a hard stop there would only cost parents extra photos.
MIN_SHARPNESS = float(os.environ.get("MIN_SHARPNESS", 100.0))
HARD_MIN_SHARPNESS = float(os.environ.get("HARD_MIN_SHARPNESS", 12.0))
SIM_MIN_SHARPNESS = 12.0   # evaluate() on the simulated set
MIN_SIDE = 500         # px; below this, small print is unreadable


def measure(path):
    g = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if g is None:
        raise ValueError(f"cannot read image: {path}")
    h, w = g.shape
    s = 1000 / w
    g2 = cv2.resize(g, (1000, int(h * s)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    blocks = cv2.resize(g2, (8, 10), interpolation=cv2.INTER_AREA).astype(float)
    return {
        "sharpness": float(cv2.Laplacian(g2, cv2.CV_64F).var()),
        "min_side": int(min(h, w)),
        "lighting_spread": float(np.percentile(blocks, 90) - np.percentile(blocks, 10)),
    }


def check(path, min_sharpness=None):
    """Return {"ok": bool, "reasons": [...], "warnings": [...], **measurements}.
    ok is False (retake) below the hard limit; between the limits ok is True with a warning."""
    m = measure(path)
    reasons, warnings = [], []
    if m["sharpness"] < (HARD_MIN_SHARPNESS if min_sharpness is None else min_sharpness):
        reasons.append("too blurry: hold the phone steady and tap to focus")
    elif min_sharpness is None and m["sharpness"] < MIN_SHARPNESS:
        warnings.append("a little blurry: a steadier photo may give a better explanation")
    if m["min_side"] < MIN_SIDE:
        reasons.append("too small: move closer so the page fills the frame")
    return {"ok": not reasons, "reasons": reasons, "warnings": warnings, **m}


def evaluate(out):
    pages = [p for p in json.loads((ROOT / "pages/pages.json").read_text()) if p["set"] == "engageny"]
    levels = {"clean": ("pages", "S1S"), "typical": ("pages/photo", "S1S_photo"), "poor": ("pages/hard", "S1S_hard")}
    rows = []
    for p in pages:
        judge = json.loads((ROOT / "results_v2/photo/judge" / f"{p['id']}.json").read_text())["scores"]
        for level, (folder, cond) in levels.items():
            r = check(ROOT / folder / p["file"], SIM_MIN_SHARPNESS)
            rows.append({"page": p["id"], "level": level, "retake": not r["ok"],
                         "sharpness": round(r["sharpness"], 1), "min_side": r["min_side"],
                         "lighting_spread": round(r["lighting_spread"], 1),
                         "judge_mistake": bool(judge[cond]["errors"])})
    out = ROOT / out
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "items.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    lines = ["# Photo-quality gate on 28 EngageNY pages", "",
             f"Rule: retake if sharpness < {SIM_MIN_SHARPNESS} or shorter side < {MIN_SIDE} px.", "",
             "| Photo level | Sharpness (median, range) | Asked to retake | Pages with a mistake | Mistakes on accepted photos |",
             "|---|---|---|---|---|"]
    for level in levels:
        d = [r for r in rows if r["level"] == level]
        s = sorted(r["sharpness"] for r in d)
        lines.append(f"| {level} | {s[len(s)//2]} ({s[0]}–{s[-1]}) | {sum(r['retake'] for r in d)} / {len(d)} | "
                     f"{sum(r['judge_mistake'] for r in d)} / {len(d)} | "
                     f"{sum(r['judge_mistake'] for r in d if not r['retake'])} / {sum(not r['retake'] for r in d)} |")
    for level in ("typical", "poor"):
        d = [r for r in rows if r["level"] == level]
        bad = [r["sharpness"] for r in d if r["judge_mistake"]]
        good = sorted(r["sharpness"] for r in d if not r["judge_mistake"])
        lines.append("")
        lines.append(f"Within {level} photos, sharpness of pages with a mistake: {bad}; median of the rest: {good[len(good)//2]}.")
    lines += ["", "Sharpness separates photo levels cleanly but does not predict which page within a level goes wrong:",
              "those mistakes come from what is on the page (for example the domino task), not from extra blur.",
              "Simulated photos only; thresholds need re-checking on real phone photos."]
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("photos", nargs="+")
    e = sub.add_parser("eval")
    e.add_argument("--out", default="results_v2/photo_quality")
    a = ap.parse_args()
    if a.cmd == "check":
        for p in a.photos:
            r = check(p)
            print(p, "OK" if r["ok"] else "RETAKE: " + "; ".join(r["reasons"]), f"(sharpness {r['sharpness']:.1f})")
    else:
        evaluate(a.out)
    sys.exit(0)
