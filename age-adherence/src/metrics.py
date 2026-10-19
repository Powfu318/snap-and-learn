"""Age-adherence metrics for explainer narration.

Readability formulas requested by the advisor (Flesch-Kincaid Grade, Gunning Fog,
Dale-Chall, Flesch Reading Ease, Spache), plus simple structure checks and a
rule-based check that the page's answer actually appears in the explanation.
"""
import json
import re
from pathlib import Path

import textstat

# Thresholds for "age-adherent" narration for K-2 (ages 5-8). Starting values;
# calibrate against real K-2 texts before the final report.
THRESHOLDS = {
    "spache": 3.0,            # Spache grade level, designed for grades 1-3
    "fk_grade": 2.5,          # Flesch-Kincaid grade level
    "avg_sentence_len": 10.0,  # words per sentence
    "max_sentence_len": 15,    # longest sentence, in words
    "min_words": 50,
    "max_words": 220,
}

_ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
         "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
_TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]


def number_words(n: int) -> str:
    if n < 20:
        return _ONES[n]
    t, o = divmod(n, 10)
    return _TENS[t] + ("" if o == 0 else "-" + _ONES[o])


def extract_narration(raw: str) -> str:
    """If the output is a JSON storyboard, return the spoken narration; else the text itself."""
    s = raw.strip()
    m = re.search(r"\{.*\}", s, re.S)
    if m:
        try:
            data = json.loads(m.group(0))
            parts = []
            for scene in data.get("scenes", []):
                if scene.get("narration"):
                    parts.append(scene["narration"])
            if parts:
                return " ".join(parts)
        except (json.JSONDecodeError, AttributeError):
            pass
    return s


def clean(text: str) -> str:
    """Normalize narration to spoken English so the formulas count it fairly."""
    t = text
    t = re.sub(r"```.*?```", " ", t, flags=re.S)
    t = re.sub(r"^\s{0,3}#{1,6}\s*", "", t, flags=re.M)          # headings
    t = re.sub(r"^\s*([-*•]|\d+[.)])\s+", "", t, flags=re.M)      # list markers
    t = re.sub(r"[*_`>|]", "", t)                                  # emphasis, tables
    t = re.sub(r"[\U0001F300-\U0001FAFF☀-➿]", "", t)    # emoji
    # Headings and list items without end punctuation become their own sentences
    t = re.sub(r"([^\s\.\!\?:;,])[ \t]*\n", r"\1.\n", t)
    t = re.sub(r"(\d)\s*\+\s*(\d)", r"\1 plus \2", t)
    t = re.sub(r"(\d)\s*[-−–]\s*(\d)", r"\1 minus \2", t)
    t = re.sub(r"\s*=\s*", " equals ", t)
    t = re.sub(r"(\d)\s*¢", r"\1 cents", t)
    t = re.sub(r"(\d):30", r"\1 thirty", t)
    t = re.sub(r"(\d):00", r"\1 o'clock", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def sentences(text: str):
    return [s for s in re.split(r"(?<=[.!?])\s+", text) if re.search(r"[A-Za-z0-9]", s)]


def words(text: str):
    return re.findall(r"[A-Za-z0-9']+", text)


def answer_mentioned(text: str, answers) -> bool:
    low = text.lower()
    for a in answers:
        a = str(a)
        if re.search(rf"(?<![\d]){re.escape(a)}(?![\d])", text):
            return True
        if a.isdigit() and int(a) < 100 and re.search(rf"\b{number_words(int(a))}\b", low):
            return True
    return False


_EASY = set((Path(textstat.__file__).parent / "resources" / "en" / "easy_words.txt").read_text().split())


def is_familiar(word: str) -> bool:
    """Dale-Chall familiar-word check that, unlike textstat, accepts numbers and
    regular inflections (dots -> dot, counting -> count, added -> add)."""
    w = word.lower().strip("'")
    if w.isdigit() or w in _EASY:
        return True
    w = re.sub(r"'(s|re|ll|ve|d|t)$", "", w)
    if w in _EASY:
        return True
    candidates = []
    if w.endswith("ies"):
        candidates.append(w[:-3] + "y")
    if w.endswith("es"):
        candidates.append(w[:-2])
    if w.endswith("s"):
        candidates.append(w[:-1])
    for suf in ("ed", "ing", "er", "est"):
        if w.endswith(suf):
            stem = w[: -len(suf)]
            candidates += [stem, stem + "e"]
            if len(stem) > 2 and stem[-1] == stem[-2]:
                candidates.append(stem[:-1])
    return any(c in _EASY for c in candidates)


def unfamiliar_words(text: str):
    return [x for x in words(text) if not is_familiar(x)]


def readability(text: str) -> dict:
    """Flesch-Kincaid, Reading Ease and Gunning Fog come from textstat.
    Dale-Chall and Spache are computed here because textstat counts every digit and
    every inflected easy word (dots, counting) as 'difficult', which badly distorts
    short math narration. Spache uses the revised (1974) formula with the Dale-Chall
    familiar-word list as a stand-in for the Spache list."""
    w = words(text)
    n_words = max(len(w), 1)
    n_sents = max(len(sentences(text)), 1)
    asl = n_words / n_sents
    pct_unfamiliar = 100 * len(unfamiliar_words(text)) / n_words
    dale = 0.1579 * pct_unfamiliar + 0.0496 * asl + (3.6365 if pct_unfamiliar > 5 else 0)
    spache = 0.121 * asl + 0.082 * pct_unfamiliar + 0.659
    return {
        "fk_grade": textstat.flesch_kincaid_grade(text),
        "reading_ease": textstat.flesch_reading_ease(text),
        "gunning_fog": textstat.gunning_fog(text),
        "dale_chall": round(dale, 2),
        "spache": round(spache, 2),
        "pct_unfamiliar": round(pct_unfamiliar, 1),
    }


def score(raw: str, answers=()) -> dict:
    narration = clean(extract_narration(raw))
    sents = sentences(narration)
    lens = [len(words(s)) for s in sents] or [0]
    w = words(narration)
    long_words = [x for x in w if textstat.syllable_count(x) >= 3 and not x.isdigit()]
    out = readability(narration)
    out.update({
        "words": len(w),
        "sentences": len(sents),
        "avg_sentence_len": round(sum(lens) / max(len(sents), 1), 2),
        "max_sentence_len": max(lens),
        "pct_3plus_syllable": round(100 * len(long_words) / max(len(w), 1), 1),
        "answer_mentioned": answer_mentioned(narration, answers),
    })
    out["passes"] = passes(out)
    return out


def passes(m: dict) -> bool:
    th = THRESHOLDS
    return (m["spache"] <= th["spache"] and m["fk_grade"] <= th["fk_grade"]
            and m["avg_sentence_len"] <= th["avg_sentence_len"]
            and m["max_sentence_len"] <= th["max_sentence_len"]
            and th["min_words"] <= m["words"] <= th["max_words"])


def feedback(raw: str, m: dict) -> str:
    """Concrete rewrite instructions for the generate-score-rewrite loop."""
    narration = clean(extract_narration(raw))
    th = THRESHOLDS
    notes = [f"Current scores: Spache {m['spache']:.1f} (target <= {th['spache']}), "
             f"Flesch-Kincaid grade {m['fk_grade']:.1f} (target <= {th['fk_grade']}), "
             f"average sentence {m['avg_sentence_len']} words (target <= {th['avg_sentence_len']}), "
             f"longest sentence {m['max_sentence_len']} words (target <= {th['max_sentence_len']}), "
             f"total {m['words']} words (target {th['min_words']}-{th['max_words']})."]
    long_s = [s for s in sentences(narration) if len(words(s)) > 10]
    if long_s:
        notes.append("Split these long sentences: " + " | ".join(long_s[:5]))
    hard = sorted({x.lower() for x in words(narration)
                   if textstat.syllable_count(x) >= 3 and not x.isdigit()})
    if hard:
        notes.append("Replace these long words with short words a 6-year-old knows (keep a math word only if "
                     "the page needs it, and explain it): " + ", ".join(hard[:15]))
    return "\n".join(notes)
