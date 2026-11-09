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
from fastapi.responses import HTMLResponse

import math_check
import metrics
import photo_quality
import prompts
import storyboard as sbv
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


def to_video_storyboard(llm, raw):
    """Explanation -> structured storyboard for the video lane, validated; one fix round if needed."""
    import json
    turns = [("user", prompts.STORYBOARD_USER.format(explanation=raw))]
    out = llm.chat(turns, system=prompts.STORYBOARD_SYSTEM)
    sb = parse(out)
    problems = sbv.validate(sb) if sb else ["not valid JSON"]
    if problems:
        turns += [("assistant", out), ("user", prompts.STORYBOARD_FIX.format(problems="\n".join(problems)))]
        out2 = llm.chat(turns, system=prompts.STORYBOARD_SYSTEM)
        sb2 = parse(out2)
        p2 = sbv.validate(sb2) if sb2 else ["not valid JSON"]
        if len(p2) <= len(problems):
            sb, problems = sb2, p2
    return sb, problems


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
async def explain(photo: UploadFile = File(...), grade: str = Form("1"), age: int = Form(0),
                  video: bool = Form(False)):
    with tempfile.NamedTemporaryFile(suffix=Path(photo.filename or "p.jpg").suffix or ".jpg", delete=False) as f:
        f.write(await photo.read())
        path = f.name
    try:
        q = photo_quality.check(path)
        if not q["ok"]:
            raise HTTPException(422, {"retake": True, "reasons": q["reasons"], "sharpness": round(q["sharpness"], 1)})
        llm = get_llm()
        system = prompts.age_system(age) if age in prompts.AGE_RULES else prompts.STRUCTURED_SYSTEM
        raw = llm.chat([("user", prompts.STRUCTURED_USER)], image=path, system=system)
        m, false = check(raw)
        rewrites = 0
        if not m["passes"] or false:
            problems = metrics.feedback(raw, m) if not m["passes"] else ""
            if false:
                problems += "\nThese sums are wrong; fix them: " + "; ".join(false)
            cand = llm.chat([("user", prompts.STRUCTURED_USER), ("assistant", raw),
                             ("user", prompts.REWRITE_USER.format(feedback=problems, previous=raw))],
                            image=path, system=system)
            cm, cfalse = check(cand)
            rewrites = 1
            if (cm["passes"], -len(cfalse)) >= (m["passes"], -len(false)):
                raw, m, false = cand, cm, cfalse
        video_sb, video_problems = (to_video_storyboard(llm, raw) if video else (None, None))
        return {
            "grade": grade, "age": age or None,
            "video_storyboard": video_sb, "video_storyboard_problems": video_problems,
            "storyboard": parse(raw),
            "scores": {"passes_k2_rule": m["passes"], "spache": m["spache"], "fk_grade": m["fk_grade"],
                       "words": m["words"], "longest_sentence": m["max_sentence_len"],
                       "false_sums": false, "rewrites": rewrites},
            "photo": {"sharpness": round(q["sharpness"], 1), "warnings": q["warnings"]},
        }
    finally:
        os.unlink(path)


DEMO_PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Snap &amp; Learn demo</title>
<style>
body{font-family:system-ui,-apple-system,sans-serif;background:#FBF8F2;color:#1F2A44;margin:0;padding:16px;max-width:760px;margin:auto}
h1{font-size:26px}label{font-weight:700;display:block;margin:12px 0 4px}
button{background:#C8692A;color:#fff;border:0;border-radius:10px;padding:12px 20px;font-size:17px;margin-top:14px}
.card{background:#F3EEE4;border-radius:12px;padding:12px 16px;margin:10px 0}
.warn{background:#F9ECE7;border-left:5px solid #B4531F}.eq{font-family:monospace;font-weight:700}
small{color:#4A5568}img{max-width:100%;border-radius:10px;margin-top:8px}
</style></head><body>
<h1>Snap &amp; Learn: photo &rarr; kid-level storyboard</h1>
<form id="f"><label>Photo of a K-2 math page</label>
<input type="file" name="photo" accept="image/*" capture="environment" required>
<label>Child's age</label><select name="age"><option value="0">K-2 default</option>
<option value="5">5</option><option value="7">7</option><option value="9">9</option></select>
<label><input type="checkbox" name="video" value="true" checked> Also make the storyboard for the video team</label>
<button>Explain it</button></form><img id="pv" hidden><div id="out"></div>
<script>
const f=document.getElementById('f'),out=document.getElementById('out'),pv=document.getElementById('pv');
f.photo.onchange=()=>{pv.src=URL.createObjectURL(f.photo.files[0]);pv.hidden=false};
const esc=s=>String(s??'').replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
f.onsubmit=async e=>{e.preventDefault();out.innerHTML='<p>Working&hellip; (about 20 seconds)</p>';const t0=Date.now();
 const r=await fetch('explain',{method:'POST',body:new FormData(f)});const j=await r.json();
 if(r.status===422){out.innerHTML='<div class="card warn"><b>Please retake the photo.</b> '+esc((j.detail.reasons||[]).join('; '))+'</div>';return}
 if(!r.ok){out.innerHTML='<div class="card warn">Error: '+esc(JSON.stringify(j))+'</div>';return}
 let h='';(j.photo.warnings||[]).forEach(w=>h+='<div class="card warn">'+esc(w)+'</div>');
 const s=j.scores;h+='<div class="card"><b>Checks:</b> K-2 reading rule '+(s.passes_k2_rule?'passed':'not passed')+
  ' &middot; false sums: '+(s.false_sums.length||'none')+' &middot; rewrites: '+s.rewrites+' &middot; '+s.words+' words &middot; '+((Date.now()-t0)/1000).toFixed(1)+' s</div>';
 const scenes=(j.storyboard&&j.storyboard.scenes)||[];
 scenes.forEach((c,i)=>{const v=c.visual||{};h+='<div class="card"><small>Scene '+(i+1)+'</small><p>'+esc(c.narration)+'</p>'+
  (v.equation?'<p class="eq">'+esc(v.equation)+'</p>':'')+'<small>'+esc((v.objects||[]).map(o=>(o.count??'')+' '+(o.kind||o.id)).join(' &middot; '))+'</small></div>'});
 if(!scenes.length)h+='<pre>'+esc(JSON.stringify(j.storyboard,null,1))+'</pre>';
 if(j.video_storyboard){const p=j.video_storyboard_problems||[];
  const url=URL.createObjectURL(new Blob([JSON.stringify(j.video_storyboard,null,2)],{type:'application/json'}));
  h+='<div class="card"><b>Video storyboard:</b> '+(p.length?'problems: '+esc(p.join('; ')):'passed every check')+
   ' &middot; <a href="'+url+'" download="storyboard.json">download JSON</a></div>'}
 out.innerHTML=h};
</script></body></html>"""


@app.get("/", response_class=HTMLResponse)
def demo():
    return DEMO_PAGE


@app.get("/health")
def health():
    return {"ok": True}
