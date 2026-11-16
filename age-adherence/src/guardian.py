"""Guardian: read the photo with confidence, ask when unsure, critique before hand-off.

Advisor feedback (Nov 9): Snap & Learn should be an intelligent companion, not a blind order taker.
For every photo it decides one of five outcomes:

  retake   the photo is too blurry, or the reader cannot make out the task
  refuse   this is not a child's school page (an app screenshot, a room, an adult document)
  ask      a specific doubt would change the explanation: ask the parent one tap-to-answer question,
           then continue with their answer (stateless: the client sends back reading + answers)
  explain  understood: write for the level the page itself implies, then a critic checks the
           explanation against the photo; one rewrite if it finds a fixable problem
  abstain  the critic still finds problems after the rewrite: say so instead of teaching it wrong

Works for any subject; the arithmetic check runs only on math pages.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import math_check  # noqa: E402
import metrics  # noqa: E402
import photo_quality  # noqa: E402
import prompts  # noqa: E402

CONF_MIN = 60          # below this, with no specific question to ask, request a clearer photo
MAX_QUESTIONS = 2      # ask at most this many questions at once


def parse(raw):
    m = re.search(r"\{.*\}", raw or "", re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return None


def read_page(llm, image):
    raw = llm.chat([("user", prompts.GUARDIAN_READER_USER)], image=image, system=prompts.GUARDIAN_READER_SYSTEM)
    return parse(raw) or {"is_learning_page": True, "readability": "unreadable",
                          "readability_issues": ["could not read the page"], "confidence": 0}


def decide(reading, answers=None):
    """Code, not the model, makes the call, so the policy is explicit and testable."""
    answers = answers or {}
    if reading.get("is_learning_page") is False:
        why = reading.get("not_learning_reason") or "it doesn't look like a school page"
        return {"status": "refuse",
                "message": f"I can only help with your child's school work, and this looks like {why}. "
                           "Try a photo of the page they are working on."}
    if reading.get("readability") == "unreadable":
        issues = "; ".join(reading.get("readability_issues") or []) or "the page is hard to read"
        return {"status": "retake", "message": f"I can't read this page well enough ({issues}). "
                                               "Please take a closer, flatter photo in good light."}
    open_q = [q for q in reading.get("questions_for_parent") or []
              if q.get("question") and q["question"] not in answers]
    if open_q and not answers:
        return {"status": "ask", "questions": open_q[:MAX_QUESTIONS]}
    if (reading.get("confidence") or 0) < CONF_MIN and not answers:
        issues = "; ".join(reading.get("readability_issues") or []) or "I'm not sure I read it right"
        return {"status": "retake", "message": f"I want to get this right for your child, but {issues}. "
                                               "Could you take a closer photo of just this problem?"}
    return {"status": "explain"}


def target_age(reading, age=None):
    if age in prompts.AGE_RULES:
        return age
    return prompts.GRADE_TO_AGE.get(str(reading.get("grade")), 7)


def write(llm, image, reading, answers, age):
    system = prompts.age_system(age) + prompts.GUARDIAN_WRITER_EXTRA
    user = prompts.GUARDIAN_WRITER_USER.format(reading=json.dumps(reading, ensure_ascii=False),
                                               answers=json.dumps(answers or {}, ensure_ascii=False))
    return system, user, llm.chat([("user", user)], image=image, system=system)


def critique(llm, image, reading, answers, raw):
    out = llm.chat([("user", prompts.CRITIC_USER.format(reading=json.dumps(reading, ensure_ascii=False),
                                                       answers=json.dumps(answers or {}, ensure_ascii=False),
                                                       explanation=raw))],
                   image=image, system=prompts.CRITIC_SYSTEM)
    return parse(out) or {"verdict": "ok", "problems": [], "confidence": 0, "unparsed": True}


def false_sums(raw, reading):
    if str(reading.get("subject", "math")).lower() != "math":
        return []
    return [c for c, ok in math_check.claims(metrics.extract_narration(raw)) if not ok]


def run(llm, image, answers=None, reading=None, age=None, photo_check=True):
    """One request. Pass back `reading` (from an earlier "ask") together with `answers` to continue."""
    trace = []
    if photo_check:
        q = photo_quality.check(image)
        if not q["ok"]:
            return {"status": "retake", "message": "The photo is too blurry. " + "; ".join(q["reasons"]),
                    "sharpness": round(q["sharpness"], 1), "trace": ["photo check: retake"]}
        trace.append(f"photo check: sharpness {q['sharpness']:.0f}" + (" (warning)" if q["warnings"] else ""))
    if reading is None:
        reading = read_page(llm, image)
        trace.append(f"reader: {reading.get('subject')} grade {reading.get('grade')}, "
                     f"{reading.get('readability')}, confidence {reading.get('confidence')}, "
                     f"{len(reading.get('questions_for_parent') or [])} question(s)")
    d = decide(reading, answers)
    if d["status"] != "explain":
        trace.append(f"decision: {d['status']}")
        return {**d, "reading": reading, "trace": trace}

    age_used = target_age(reading, age)
    system, user, raw = write(llm, image, reading, answers, age_used)
    trace.append(f"writer: age {age_used} (" + ("chosen" if age in prompts.AGE_RULES else f"from grade {reading.get('grade')}") + ")")
    sums = false_sums(raw, reading)
    crit = critique(llm, image, reading, answers, raw)
    trace.append(f"critic: {crit.get('verdict')}" + (f", false sums {sums}" if sums else ""))
    rewrites = 0
    if crit.get("verdict") == "fix" or sums:
        problems = (crit.get("problems") or []) + [f"false sum: {s}" for s in sums]
        fix_user = prompts.REWRITE_FACTS_USER.format(errors="\n".join(f"- {p}" for p in problems),
                                                     facts=json.dumps(reading, ensure_ascii=False)[:3000],
                                                     previous=raw)
        raw2 = llm.chat([("user", user), ("assistant", raw), ("user", fix_user)], image=image, system=system)
        rewrites = 1
        sums2 = false_sums(raw2, reading)
        crit2 = critique(llm, image, reading, answers, raw2)
        trace.append(f"rewrite; critic: {crit2.get('verdict')}" + (f", false sums {sums2}" if sums2 else ""))
        raw, sums, crit = raw2, sums2, crit2
    if crit.get("verdict") == "unsure" and (crit.get("question") or {}).get("question") and not answers:
        trace.append("decision: ask (critic)")
        return {"status": "ask", "questions": [{"about": "critic", **crit["question"]}],
                "reading": reading, "trace": trace}
    if crit.get("verdict") == "fix" or sums:
        trace.append("decision: abstain")
        return {"status": "abstain", "problems": (crit.get("problems") or []) + [f"false sum: {s}" for s in sums],
                "message": "I'm not confident this explanation is right, so I won't show it. "
                           "Try a clearer photo of just this problem.",
                "reading": reading, "trace": trace}
    trace.append("decision: explain")
    return {"status": "explain", "explanation": parse(raw), "raw": raw, "age": age_used,
            "grade": reading.get("grade"), "subject": reading.get("subject"),
            "scores": {**{k: v for k, v in metrics.score(raw).items() if k in ("passes", "words", "spache")},
                       "false_sums": sums, "rewrites": rewrites},
            "critic": crit, "reading": reading, "trace": trace}
