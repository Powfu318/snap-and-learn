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
import guardian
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
async def explain(photo: UploadFile = File(...), age: int = Form(0), video: bool = Form(False),
                  answers: str = Form(""), reading: str = Form(""), grade: str = Form("")):
    """Guardian flow. Returns {"status": explain | ask | retake | refuse | abstain, ...}.
    After "ask", call again with the same photo plus `reading` (from the response) and `answers`
    ({question: chosen option}) to continue."""
    import json
    with tempfile.NamedTemporaryFile(suffix=Path(photo.filename or "p.jpg").suffix or ".jpg", delete=False) as f:
        f.write(await photo.read())
        path = f.name
    try:
        q = photo_quality.check(path)
        llm = get_llm()
        res = guardian.run(llm, path, answers=json.loads(answers) if answers else None,
                           reading=json.loads(reading) if reading else None, age=age or None)
        res["photo"] = {"sharpness": round(q["sharpness"], 1), "warnings": q["warnings"]}
        if res["status"] == "explain":
            res["storyboard"] = res.pop("explanation")
            if video:
                res["video_storyboard"], res["video_storyboard_problems"] = to_video_storyboard(llm, res["raw"])
        res.pop("raw", None)
        return res
    finally:
        os.unlink(path)


DEMO_PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Snap &amp; Learn demo</title>
<style>
body{font-family:system-ui,-apple-system,sans-serif;background:#FBF8F2;color:#1F2A44;margin:0;padding:16px;max-width:760px;margin:auto}
h1{font-size:26px}label{font-weight:700;display:block;margin:12px 0 4px}
button{background:#C8692A;color:#fff;border:0;border-radius:10px;padding:12px 20px;font-size:17px;margin-top:14px;cursor:pointer}
button.opt{background:#1F2A44;margin:6px 8px 0 0;padding:10px 16px}
.card{background:#F3EEE4;border-radius:12px;padding:12px 16px;margin:10px 0}
.warn{background:#F9ECE7;border-left:5px solid #B4531F}.ask{background:#E7F1FB;border-left:5px solid #1F2A44}
small{color:#4A5568}img{max-width:100%;border-radius:10px;margin-top:8px}.log{font-family:monospace;font-size:13px;color:#4A5568}
</style></head><body>
<h1>Snap &amp; Learn: photo &rarr; kid-level explanation</h1>
<form id="f"><label>Photo of your child's page (math, reading, science&hellip;)</label>
<input type="file" name="photo" accept="image/*" capture="environment" required>
<label>Child's age</label><select name="age"><option value="0">Auto: read the level from the page</option>
<option value="5">5</option><option value="7">7</option><option value="9">9</option></select>
<label><input type="checkbox" name="video" value="true"> Also make the storyboard for the video team</label>
<button>Explain it</button></form><img id="pv" hidden><div id="out"></div>
<script>
const f=document.getElementById('f'),out=document.getElementById('out'),pv=document.getElementById('pv');
f.photo.onchange=()=>{pv.src=URL.createObjectURL(f.photo.files[0]);pv.hidden=false};
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let state={reading:null,answers:{},asked:[]};
async function send(extra){out.innerHTML='<p>Thinking&hellip; (about 30 seconds)</p>';const t0=Date.now();
 const fd=new FormData(f);if(extra){fd.set('reading',JSON.stringify(state.reading));fd.set('answers',JSON.stringify(state.answers))}
 const r=await fetch('explain',{method:'POST',body:fd});const j=await r.json();show(j,(Date.now()-t0)/1000)}
f.onsubmit=e=>{e.preventDefault();state={reading:null,answers:{},asked:[]};send(false)};
function show(j,secs){let h='';
 if(j.status==='ask'){state.reading=j.reading;state.asked=j.questions||[];
  h+='<div class="card ask"><b>Before I explain, a quick question:</b>';
  state.asked.forEach((q,i)=>{h+='<p>'+esc(q.question)+'</p>'+(q.options||[]).map(o=>'<button type="button" class="opt" data-q="'+i+'" data-o="'+esc(o)+'">'+esc(o)+'</button>').join('')});
  h+='</div>'}
 else if(j.status==='explain'){
  (j.photo&&j.photo.warnings||[]).forEach(w=>h+='<div class="card warn">'+esc(w)+'</div>');
  const s=j.scores||{};h+='<div class="card"><b>'+esc(j.subject||'')+', grade '+esc(j.grade)+'</b> &rarr; written for age '+esc(j.age)+
   ' &middot; critic: '+esc((j.critic||{}).verdict)+' &middot; rewrites: '+s.rewrites+' &middot; '+(s.words||'')+' words &middot; '+secs.toFixed(0)+' s</div>';
  ((j.storyboard||{}).scenes||[]).forEach((c,i)=>{h+='<div class="card"><small>Scene '+(i+1)+'</small><p>'+esc(c.narration)+'</p></div>'});
  if(j.video_storyboard){const p=j.video_storyboard_problems||[];
   const url=URL.createObjectURL(new Blob([JSON.stringify(j.video_storyboard,null,2)],{type:'application/json'}));
   h+='<div class="card"><b>Video storyboard:</b> '+(p.length?'problems: '+esc(p.join('; ')):'passed every check')+' &middot; <a href="'+url+'" download="storyboard.json">download JSON</a></div>'}}
 else{const title={retake:"Please retake the photo",refuse:"This isn’t a school page",abstain:"I’m not confident enough to explain this"}[j.status]||j.status;
  h+='<div class="card warn"><b>'+esc(title)+'</b><p>'+esc(j.message||JSON.stringify(j))+'</p>'+((j.problems||[]).length?'<small>'+esc(j.problems.join('; '))+'</small>':'')+'</div>'}
 if(j.trace)h+='<div class="card log"><b>How it decided</b><br>'+j.trace.map(esc).join('<br>')+'</div>';
 out.innerHTML=h;
 out.querySelectorAll('button.opt').forEach(b=>b.onclick=()=>{const q=state.asked[+b.dataset.q];state.answers[q.question]=b.dataset.o;
  if(Object.keys(state.answers).length>=state.asked.length)send(true);else b.parentElement.querySelectorAll('[data-q="'+b.dataset.q+'"]').forEach(x=>x.disabled=true)})}
</script></body></html>"""


@app.get("/", response_class=HTMLResponse)
def demo():
    return DEMO_PAGE


@app.get("/health")
def health():
    return {"ok": True}
