FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg libsm6 libxext6 libgl1-mesa-glx curl \
    && rm -rf /var/lib/apt/lists/*

# /workspace is Python root; worker package at /workspace/worker/
# api package at /workspace/api/ (mounted from host)
WORKDIR /workspace

COPY . ./worker/

RUN pip install --no-cache-dir -r ./worker/requirements.txt

ENV PYTHONPATH=/workspace

CMD ["python", "-m", "worker.main"]
