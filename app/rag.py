# rag.py - small retrieval + simple generation pipeline
# It loads a local FAISS index and embeddings and provides a generate(context) function.
# Replace or wrap the generate() content to call a real LM (OpenAI, Databricks, HF).


import os
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
from typing import List, Tuple
from .config import settings

# Initialize transformer model for embeddings (small, fast)
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"

class RAG:
    def __init__(self, model_dir: str = None):
        self.model_dir = model_dir or settings.MODEL_DIR
        # Load sentence transformer for computing query embeddings
        self.embedder = SentenceTransformer(EMBED_MODEL_NAME)
        self.index = None
        self.id_to_doc = {}
        self._load_index()

    def _load_index(self):
        # Attempt to load faiss index and metadata
        index_path = os.path.join(self.model_dir, "faiss.index")
        meta_path = os.path.join(self.model_dir, "meta.npy")
        if os.path.exists(index_path) and os.path.exists(meta_path):
            # Load faiss index
            self.index = faiss.read_index(index_path)
            # Load metadata (documents list)
            self.id_to_doc = np.load(meta_path, allow_pickle=True).item()
        else:
            # initialize empty index (we expect databricks job to create it)
            self.index = faiss.IndexFlatL2(384)  # all-MiniLM-L6-v2 embedding dim = 384
            self.id_to_doc = {}
    
    def add_documents(self, docs: List[str]):
        # utility for adding docs locally for dev
        embeddings = self.embedder.encode(docs, convert_to_numpy=True, show_progress_bar=False)
        start_id = len(self.id_to_doc)
        for i, d in enumerate(docs):
            self.id_to_doc[start_id + i] = d
        if not self.index.is_trained:
            # IndexFlatL2 doesn't need training, for other indices you'd train here.
            pass
        self.index.add(embeddings.astype('float32'))

    def retrieve(self, query: str, top_k: int = None) -> List[Tuple[int, float]]:
        # compute embedding for query and search
        k = top_k or settings.TOP_K
        q_emb = self.embedder.encode([query], convert_to_numpy=True).astype('float32')
        if self.index.ntotal == 0:
            return []
        D, I = self.index.search(q_emb, k)  # distances, indices
        results = []
        for dist, idx in zip(D[0], I[0]):
            if idx == -1:
                continue
            results.append((int(idx), float(dist)))
        return results

    def generate(self, query: str) -> dict:
        # RAG flow:
        # 1. retrieve top passages
        # 2. use a simple template to "generate" the answer
        # Replace step 2 with a call to an LLM that is provided query+context.
        hits = self.retrieve(query)
        contexts = [self.id_to_doc.get(idx, "") for idx, _ in hits]
        answer = "Answer (toy):" + " ".join(contexts[:3])  # toy generation
        return {"query": query, "answer": answer, "retrieved_count": len(contexts), "contexts": contexts}

# Provide a single global instance for the app
_global_rag = None

def get_rag():
    global _global_rag
    if _global_rag is None:
        _global_rag = RAG()
    return _global_rag
