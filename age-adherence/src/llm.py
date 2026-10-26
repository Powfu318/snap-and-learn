"""Small provider-agnostic client: send a page image plus prompts, get text back.

Providers:
  anthropic  - env ANTHROPIC_API_KEY
  openai     - any OpenAI-compatible endpoint: env OPENAI_API_KEY, optional OPENAI_BASE_URL
               (works for OpenAI, Gemini's OpenAI endpoint, Groq, Cerebras, OpenRouter, Together...)
"""
import base64
import mimetypes
import os
import threading
import time


def _image_b64(path):
    mime = mimetypes.guess_type(str(path))[0] or "image/png"
    with open(path, "rb") as f:
        return mime, base64.b64encode(f.read()).decode()


class LLM:
    def __init__(self, provider: str, model: str, temperature: float = 0.7, max_tokens: int = 1200):
        self.provider, self.model = provider, model
        self.temperature, self.max_tokens = temperature, max_tokens
        self.usage = {"calls": 0, "input_tokens": 0, "output_tokens": 0}
        self._lock = threading.Lock()
        if provider == "anthropic":
            import anthropic
            # Keys that are not scoped to a workspace need the workspace id on every request.
            ws = os.environ.get("ANTHROPIC_WORKSPACE_ID")
            self.client = anthropic.Anthropic(default_headers={"anthropic-workspace-id": ws} if ws else None)
        elif provider == "vertex":
            # Claude on Google Cloud (Vertex AI / Agent Platform), billed to the GCP project.
            # Auth: `gcloud auth application-default login` locally, or the service account on Cloud Run.
            from anthropic import AnthropicVertex
            self.client = AnthropicVertex(project_id=os.environ["GOOGLE_CLOUD_PROJECT"],
                                          region=os.environ.get("CLOUD_ML_REGION", "global"))
        elif provider == "gemini":
            # Gemini on Vertex AI through the REST API with Google credentials (no API key: our
            # org policy blocks keys). In Colab: google.colab.auth.authenticate_user() first.
            import google.auth
            from google.auth.transport.requests import Request
            self._creds, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"])
            self._Request = Request
            self.project = os.environ["GOOGLE_CLOUD_PROJECT"]
            self.location = os.environ.get("GOOGLE_CLOUD_LOCATION", "global")
            self.client = None
        elif provider == "openai":
            from openai import OpenAI
            self.client = OpenAI(base_url=os.environ.get("OPENAI_BASE_URL"))
        else:
            raise ValueError(f"unknown provider {provider}")

    def chat(self, user_turns, image=None, system=None, retries=3):
        """user_turns: list of (role, text) pairs; the image is attached to the first user turn."""
        for attempt in range(retries):
            try:
                return self._chat(user_turns, image, system)
            except Exception as e:  # network or rate limit
                if attempt == retries - 1:
                    raise
                time.sleep(2 ** attempt * 3)
                print(f"  retry after error: {e}")

    def _chat(self, turns, image, system):
        if self.provider == "gemini":
            return self._gemini(turns, image, system)
        if self.provider in ("anthropic", "vertex"):
            msgs = []
            for i, (role, text) in enumerate(turns):
                content = [{"type": "text", "text": text}]
                if i == 0 and image:
                    mime, data = _image_b64(image)
                    content.insert(0, {"type": "image", "source": {"type": "base64", "media_type": mime, "data": data}})
                msgs.append({"role": role, "content": content})
            kw = {"system": system} if system else {}
            # Current Anthropic SDKs no longer take a temperature argument; models use their defaults.
            r = self.client.messages.create(model=self.model, max_tokens=self.max_tokens, messages=msgs, **kw)
            self._count(r.usage.input_tokens, r.usage.output_tokens)
            return "".join(b.text for b in r.content if b.type == "text")
        msgs = [{"role": "system", "content": system}] if system else []
        for i, (role, text) in enumerate(turns):
            if i == 0 and image:
                mime, data = _image_b64(image)
                msgs.append({"role": role, "content": [
                    {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{data}"}},
                    {"type": "text", "text": text}]})
            else:
                msgs.append({"role": role, "content": text})
        r = self.client.chat.completions.create(model=self.model, messages=msgs,
                                                temperature=self.temperature, max_tokens=self.max_tokens)
        if r.usage:
            self._count(r.usage.prompt_tokens, r.usage.completion_tokens)
        return r.choices[0].message.content

    def _count(self, inp, out):
        with self._lock:
            self.usage["calls"] += 1
            self.usage["input_tokens"] += inp
            self.usage["output_tokens"] += out

    def _gemini(self, turns, image, system):
        import requests
        if not self._creds.valid:
            self._creds.refresh(self._Request())
        host = "aiplatform.googleapis.com" if self.location == "global" else f"{self.location}-aiplatform.googleapis.com"
        url = (f"https://{host}/v1/projects/{self.project}/locations/{self.location}"
               f"/publishers/google/models/{self.model}:generateContent")
        contents = []
        for i, (role, text) in enumerate(turns):
            parts = [{"text": text}]
            if i == 0 and image:
                mime, data = _image_b64(image)
                parts.insert(0, {"inline_data": {"mime_type": mime, "data": data}})
            contents.append({"role": "model" if role == "assistant" else "user", "parts": parts})
        body = {"contents": contents, "generationConfig": {"maxOutputTokens": max(self.max_tokens, 8000)}}
        if system:
            body["systemInstruction"] = {"parts": [{"text": system}]}
        r = requests.post(url, json=body, headers={"Authorization": f"Bearer {self._creds.token}"}, timeout=300)
        if r.status_code != 200:
            raise RuntimeError(f"Gemini {r.status_code}: {r.text[:300]}")
        d = r.json()
        u = d.get("usageMetadata", {})
        self._count(u.get("promptTokenCount", 0), u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0))
        cand = (d.get("candidates") or [{}])[0]
        return "".join(p.get("text", "") for p in cand.get("content", {}).get("parts", []) if not p.get("thought"))
