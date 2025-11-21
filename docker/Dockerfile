# Dockerfile - builds a container running the FastAPI app with uvicorn.
FROM python:3.11-slim

# set working dir
WORKDIR /app

# copy only requirements first for faster rebuilds
COPY app/requirements.txt /app/requirements.txt

# system deps for faiss and sentence-transformers; slim image minimal apt
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential git wget && \
    rm -rf /var/lib/apt/lists/*

# install python deps
RUN pip install --upgrade pip
RUN pip install -r /app/requirements.txt

# copy app code
COPY app /app

# create data dir and set the model dir environment var to where databricks artifacts will be mounted
RUN mkdir -p /data/model
ENV MODEL_DIR=/data/model

EXPOSE 8000

# Start uvicorn (prod you might use gunicorn + uvicorn workers)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
