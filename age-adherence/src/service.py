"""The age-adherence lane as one web service: photo in, checked storyboard out.

POST /explain  (multipart: photo, grade=K|1|2)
  1. photo-quality gate      very blurry or tiny photo -> 422 with a retake message, no model call;
                             a little blurry -> continue, with a warning in the response
  2. explanation             Claude (Vertex AI or Anthropic API) with the structured prompt
  3. quality gate            K-2 readability rule + rule-based math check; if either fails,
                             one rewrite with the specific feedback, keep the better version
  4. response                storyboard JSON + scores, ready for the video lane

Run locally:   uvicorn service:app --app-dir src --port 8080
Configure:     default is Gemini 4 Argon on Vertex AI (school project; sign in with gcloud, no API key):
               GOOGLE_CLOUD_PROJECT=spring-2026-truecomp GOOGLE_CLOUD_LOCATION=global
               Claude: LLM_PROVIDER=vertex MODEL=claude-sonnet-5-5 (once access is approved),
               or LLM_PROVIDER=anthropic with ANTHROPIC_API_KEY
Offline demo:  LLM_PROVIDER=replay REPLAY_FILE=<saved model output>  (no model call, no cost)
"""
import os
import re
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile

import math_check
import metrics
import photo_quality
import prompts
from llm import LLM

app = FastAPI(title="Snap & Learn: age-adherence service")


class Replay:
    """Stand-in for the model: returns a saved output. For demos and tests without API cost."""
    def __init__(self, path):
        self.text = Path(path).read_text()

    def chat(self, *a, **k):
        return self.text


def get_llm():
    provider = os.environ.get("LLM_PROVIDER", "gemini")
    if provider == "replay":
        return Replay(os.environ["REPLAY_FILE"])
    return LLM(provider, os.environ.get("MODEL", "gemini-4-argon"), max_tokens=2000)


def check(raw):
    m = metrics.score(raw)
    false = [c for c, ok in math_check.claims(metrics.extract_narration(raw)) if not ok]
    return m, false


def parse(raw):
    match = re.search(r"\{.*\}", raw, re.S)
    if not match:
        return None
    import json
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return None


@app.post("/explain")
async def explain(photo: UploadFile = File(...), grade: str = Form("1")):
    with tempfile.NamedTemporaryFile(suffix=Path(photo.filename or "p.jpg").suffix or ".jpg", delete=False) as f:
        f.write(await photo.read())
        path = f.name
    try:
        q = photo_quality.check(path)
        if not q["ok"]:
            raise HTTPException(422, {"retake": True, "reasons": q["reasons"], "sharpness": round(q["sharpness"], 1)})
        llm = get_llm()
        raw = llm.chat([("user", prompts.STRUCTURED_USER)], image=path, system=prompts.STRUCTURED_SYSTEM)
        m, false = check(raw)
        rewrites = 0
        if not m["passes"] or false:
            problems = metrics.feedback(raw, m) if not m["passes"] else ""
            if false:
                problems += "\nThese sums are wrong; fix them: " + "; ".join(false)
            cand = llm.chat([("user", prompts.STRUCTURED_USER), ("assistant", raw),
                             ("user", prompts.REWRITE_USER.format(feedback=problems, previous=raw))],
                            image=path, system=prompts.STRUCTURED_SYSTEM)
            cm, cfalse = check(cand)
            rewrites = 1
            if (cm["passes"], -len(cfalse)) >= (m["passes"], -len(false)):
                raw, m, false = cand, cm, cfalse
        return {
            "grade": grade,
            "storyboard": parse(raw),
            "scores": {"passes_k2_rule": m["passes"], "spache": m["spache"], "fk_grade": m["fk_grade"],
                       "words": m["words"], "longest_sentence": m["max_sentence_len"],
                       "false_sums": false, "rewrites": rewrites},
            "photo": {"sharpness": round(q["sharpness"], 1), "warnings": q["warnings"]},
        }
    finally:
        os.unlink(path)


@app.get("/health")
def health():
    return {"ok": True}
