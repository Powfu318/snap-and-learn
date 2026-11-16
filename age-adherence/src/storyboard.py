"""Validate a structured storyboard (the hand-off format to the video lane).

Checks, all free and instant:
  1. shape       required fields, counts are whole numbers 0-20, action targets exist
  2. equations   every equation shown on screen is true ("?" allowed as the blank)
  3. agreement   every number the narration says appears on screen in that scene,
                 as an object count, in the equation, or as the scene's goal ("make 10"), so the picture never
                 contradicts the voice (e.g. narration "6 more" with 8 dimes drawn)

Usage: python src/storyboard.py examples/toby_storyboard.json
"""
import json
import re
import sys

ACTIONS = {"appear", "count", "circle", "move_together", "highlight", "show_equation", "question"}
WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
         "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
         "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20}


def numbers(text):
    out = {int(n) for n in re.findall(r"\b\d+\b", text)}
    out |= {WORDS[w] for w in re.findall(r"[a-z]+", text.lower()) if w in WORDS}
    return out


def equation_true(eq):
    if "=" not in eq or "?" in eq:
        return True
    sides = [s.strip() for s in eq.split("=")]
    if not all(re.fullmatch(r"[\d\s+\-]+", s) for s in sides):
        return False
    vals = [eval(s) for s in sides]  # only digits, spaces, + and - reach here
    return all(v == vals[0] for v in vals)


def validate(sb):
    problems = []
    for k in ("concept", "answer", "scenes", "check_question"):
        if k not in sb:
            problems.append(f"missing field: {k}")
    if not isinstance(sb.get("scenes"), list) or not all(isinstance(sc, dict) and isinstance(sc.get("visual"), dict)
                                                          for sc in sb.get("scenes") or [None]):
        return problems + ["scenes must be a list, each with a structured visual (objects, equation, actions)"]
    for sc in sb.get("scenes", []):
        sid, v = sc.get("id"), sc.get("visual", {})
        objs = {o["id"]: o for o in v.get("objects", [])}
        for o in objs.values():
            if not isinstance(o.get("count"), int) or not 0 <= o["count"] <= 20:
                problems.append(f"scene {sid}: object {o['id']} has a bad count {o.get('count')}")
        known = set(objs) | {o.get("into") for o in v.get("actions", [])}
        prev = set()
        for s in sb["scenes"]:
            if s is sc:
                break
            prev |= {o["id"] for o in s["visual"].get("objects", [])}
        for a in v.get("actions", []):
            if a.get("type") not in ACTIONS:
                problems.append(f"scene {sid}: unknown action {a.get('type')}")
            for t in [a.get("target")] + a.get("targets", []):
                if t and t not in known | prev:
                    problems.append(f"scene {sid}: action refers to unknown object {t}")
        eq = v.get("equation") or ""
        if eq and not equation_true(eq):
            problems.append(f"scene {sid}: equation is false: {eq}")
        shown = {o["count"] for o in objs.values()} | numbers(eq) | ({v["goal"]} if v.get("goal") is not None else set())
        # counting out loud ("1, 2, 3 ... 10") is fine when the scene counts a group of that size
        counted = [objs[a["target"]]["count"] for a in v.get("actions", [])
                   if a.get("type") == "count" and a.get("target") in objs and isinstance(objs[a["target"]].get("count"), int)]
        if counted:
            shown |= set(range(1, max(counted) + 1))
        missing = numbers(sc.get("narration", "")) - shown
        if missing:
            problems.append(f"scene {sid}: narration says {sorted(missing)} but the screen does not show it")
    return problems


if __name__ == "__main__":
    for path in sys.argv[1:]:
        p = validate(json.load(open(path)))
        print(path, "OK" if not p else "\n  " + "\n  ".join(p))
