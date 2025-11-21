"""
A Databricks-compatible script (or notebook cell code) to:
1) load documents (from DBFS / ADLS / mounted storage),
2) compute embeddings via sentence-transformers,
3) build a FAISS index,
4) persist index and meta to DBFS (/dbfs/tmp/genai/), and
5) register artifacts with MLflow (optional).
"""
import os
import json
from sentence_transformers import SentenceTransformer
import numpy as np
import faiss
import mlflow
from mlflow.models.signature import infer_signature

# Config - in Databricks provide these via notebook widgets or environment
DATA_DIR = "/dbfs/tmp/genai/docs"       # where raw docs are placed
ARTIFACT_DIR = "/dbfs/tmp/genai/model"  # where we write faiss.index and meta
EMBED_MODEL = "all-MiniLM-L6-v2"

os.makedirs(ARTIFACT_DIR, exist_ok=True)

# Step 1: load docs (simple approach: one text file per doc)
docs = []
for fname in os.listdir(DATA_DIR):
    if fname.endswith(".txt"):
        with open(os.path.join(DATA_DIR, fname), "r", encoding="utf-8") as f:
            docs.append(f.read().strip())

# Step 2: embeddings
embedder = SentenceTransformer(EMBED_MODEL)
embs = embedder.encode(docs, convert_to_numpy=True, show_progress_bar=True).astype('float32')

# Step 3: build faiss index (FlatL2 for simplicity)
dimension = embs.shape[1]
index = faiss.IndexFlatL2(dimension)
index.add(embs)

# Step 4: persist index and metadata to DBFS
faiss.write_index(index, os.path.join(ARTIFACT_DIR, "faiss.index"))
# Save id->doc mapping as numpy dict
import numpy as np
meta = {i: docs[i] for i in range(len(docs))}
np.save(os.path.join(ARTIFACT_DIR, "meta.npy"), meta)

# Optional: register with MLflow as a model artifact (so your app can download from MLflow)
with mlflow.start_run():
    # log artifacts
    mlflow.log_artifacts(ARTIFACT_DIR, artifact_path="genai_model")
    # infer simple signature using sample input/output
    sig = infer_signature(["hello"], [{"answer": "toy"}])
    mlflow.log_param("embed_model", EMBED_MODEL)
    # Optionally register a model (requires MLflow model registry permissions)
    # mlflow.pyfunc.log_model("genai_model", python_model=..., artifacts=..., signature=sig)
