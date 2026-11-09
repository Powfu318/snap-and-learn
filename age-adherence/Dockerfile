# Age-adherence service for Cloud Run: photo in, checked storyboard out
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt "anthropic[vertex]" google-auth requests "setuptools<81" fastapi uvicorn python-multipart opencv-python-headless
COPY src/ src/
# Default: Gemini 4 Argon on Vertex AI via the service account (no API key). For Claude: LLM_PROVIDER=vertex MODEL=claude-sonnet-5-5
ENV LLM_PROVIDER=gemini MODEL=gemini-4-argon GOOGLE_CLOUD_LOCATION=global CLOUD_ML_REGION=global PORT=8080
CMD exec uvicorn service:app --app-dir src --host 0.0.0.0 --port ${PORT}
