"""Rule-based arithmetic checker for narration.

Finds every arithmetic or comparison claim a narration makes and checks it:
  "2 plus 3 equals 5", "8 + 2 = 10", "10 minus 4 is 6", "3 and 4 make 7",
  "6 is 4 and 2", "7 equals 5 plus 2", "6 is more than 5", "4 is fewer than 7",
  chains like "1 plus 9 plus 6 equals 16". Number words up to 100 are read as numbers.
No model involved, so it is free, instant and never hallucinates; it only sees what is written,
so it cannot catch miscounts or wrong objects. Used as a cheap first guardrail.

Usage: python src/math_check.py RUN_DIR... --out results_v2/math_check
"""
import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import metrics  # noqa: E402

ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
        "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
N = r"(\d+)"
PLUS = r"(?:plus|\+|add)"
MINUS = r"(?:minus|take away|-)"
EQ = r"(?:equals|equal|=|is|makes|make|gives us|gives)"


def words_to_digits(t):
    t = re.sub(r"\b(\d+|one|two|three|four|five|six|seven|eight|nine) ten\b", r"\1 tens", t, flags=re.I)  # "1 ten" is a place value
    for tw, v in TENS.items():
        for i, o in enumerate(ONES[1:10], 1):
            t = re.sub(rf"\b{tw}[- ]{o}\b", str(v + i), t, flags=re.I)
        t = re.sub(rf"\b{tw}\b", str(v), t, flags=re.I)
    for i, o in enumerate(ONES):
        t = re.sub(rf"\b{o}\b", str(i), t, flags=re.I)
    return t


def _value(expr):
    nums = re.findall(rf"({PLUS}|{MINUS})?\s*(\d+)", expr)
    total = 0
    for op, n in nums:
        total = total - int(n) if op and re.fullmatch(MINUS, op) else total + int(n)
    return total


def claims(text):
    """Return [(claim text, is_true)] for every arithmetic, place-value or comparison claim."""
    t = words_to_digits(metrics.clean(text)).replace("(", " ").replace(")", " ")
    t = re.sub(r"(\d+) groups? of (\d+)", lambda m: str(int(m.group(1)) * int(m.group(2))), t)
    out, seen = [], set()

    def add(span, ok):
        if span not in seen:
            seen.add(span)
            out.append((span, ok))

    # place value: "3 tens and 4 ones is 34", "47 is 4 tens and 7 ones"; then read "a tens and b ones" as a number
    TO = r"(\d+) tens? (?:and|plus|\+) (\d+) ones?"
    for m in re.finditer(rf"\b{TO} (?:is|are|make|makes|equals)\s*(\d+)\b", t):
        add(m.group(0), 10 * int(m.group(1)) + int(m.group(2)) == int(m.group(3)))
    for m in re.finditer(rf"\b(\d+) (?:is|equals) {TO}", t):
        add(m.group(0), int(m.group(1)) == 10 * int(m.group(2)) + int(m.group(3)))
    t = re.sub(TO, lambda m: str(10 * int(m.group(1)) + int(m.group(2))), t)
    # any other "N tens" is a count of tens ("4 tens plus 2 tens equals 6 tens"): keep the count, drop the unit
    t = re.sub(r"(\d+) tens?\b", r"\1", t)
    # drop up to 2 object words between a number and an operator: "5 dots plus 3 dots" -> "5 plus 3"
    t = re.sub(r"(\d+)\s+(?:[a-z]+\s+){1,2}?(?=(?:plus|minus|and|equals|is|makes?)\b)", r"\1 ", t)

    expr = rf"\d+(?:\s*(?:{PLUS}|{MINUS})\s*\d+)*"
    # equations with an operator on at least one side: "2 + 3 = 5", "5 + 2 = 4 + 3", "7 = 5 + 2"
    for m in re.finditer(rf"\b({expr})\s*({EQ})\s*({expr})\b", t):
        left, word, right = m.group(1), m.group(2), m.group(3)
        has_op = lambda x: re.search(rf"{PLUS}|{MINUS}", x)
        if word == "is" and not has_op(left):  # "Plate 1 is 2 plus 3": a label, not a claim
            continue
        if has_op(left) or has_op(right):
            add(m.group(0), _value(left) == _value(right))
    # "a and b make c", "c is a and b"
    for m in re.finditer(r"\b(\d+) and (\d+) (?:make|makes)\s*(\d+)\b", t):
        add(m.group(0), int(m.group(1)) + int(m.group(2)) == int(m.group(3)))
    for m in re.finditer(r"\b(\d+) is (\d+) and (\d+)\b(?! (?:more|less|fewer))", t):
        add(m.group(0), int(m.group(1)) == int(m.group(2)) + int(m.group(3)))
    # comparisons
    for m in re.finditer(r"\b(\d+) is (more|greater|bigger|less|fewer|smaller) than (\d+)\b", t):
        a, b = int(m.group(1)), int(m.group(3))
        add(m.group(0), a > b if m.group(2) in ("more", "greater", "bigger") else a < b)
    return out


def main(run_dirs, out_dir):
    pages = {p["id"]: p for p in json.loads((ROOT / "pages" / "pages.json").read_text())}
    rows = []
    for run in run_dirs:
        for cond_dir in sorted((run / "raw").iterdir()):
            if cond_dir.name == "READ":
                continue
            jdir = run / "judge"
            for f in sorted(cond_dir.glob("*.txt")):
                cl = claims(metrics.extract_narration(f.read_text()))
                wrong = [c for c, ok in cl if not ok]
                jf = jdir / f"{f.stem}.json"
                jerr = None
                if jf.exists():
                    sc = json.loads(jf.read_text())["scores"].get(cond_dir.name)
                    jerr = len(sc.get("errors") or []) > 0 if sc else None
                rows.append({"run": f"{run.parent.name}/{run.name}", "condition": cond_dir.name, "page": f.stem,
                             "set": pages.get(f.stem, {}).get("set"), "claims": len(cl), "wrong_claims": len(wrong),
                             "wrong_text": " | ".join(wrong), "judge_flagged_error": jerr})
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "math_check_items.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    by = defaultdict(list)
    for r in rows:
        by[(r["run"].split("/")[0], r["condition"])].append(r)
    lines = ["| Results | Condition | Items | Arithmetic claims | Items with a false claim | ...also flagged by judge |",
             "|---|---|---|---|---|---|"]
    for (res, c), rs in sorted(by.items()):
        bad = [r for r in rs if r["wrong_claims"]]
        both = [r for r in bad if r["judge_flagged_error"]]
        judged = [r for r in bad if r["judge_flagged_error"] is not None]
        lines.append(f"| {res} | {c} | {len(rs)} | {sum(r['claims'] for r in rs)} | {len(bad)} | "
                     f"{len(both)}/{len(judged) if judged else '-'} |")
    (out_dir / "math_check_summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--out", default=str(ROOT / "results_v2" / "math_check"))
    a = ap.parse_args()
    main([Path(r) for r in a.runs], Path(a.out))
