FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg curl && rm -rf /var/lib/apt/lists/*

# /workspace is the Python root; api package lives at /workspace/api/
# so "from api.X import Y" works with PYTHONPATH=/workspace
WORKDIR /workspace

COPY . ./api/

RUN pip install --no-cache-dir -r ./api/requirements.txt

RUN mkdir -p /workspace/data/uploads

ENV PYTHONPATH=/workspace

EXPOSE 8000

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload", "--reload-dir", "/workspace/api"]
