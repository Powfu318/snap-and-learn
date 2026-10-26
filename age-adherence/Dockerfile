# Age-adherence service for Cloud Run: photo in, checked storyboard out
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt "anthropic[vertex]" fastapi uvicorn python-multipart opencv-python-headless
COPY src/ src/
ENV LLM_PROVIDER=vertex MODEL=claude-sonnet-5-5 CLOUD_ML_REGION=global PORT=8080
CMD exec uvicorn service:app --app-dir src --host 0.0.0.0 --port ${PORT}
