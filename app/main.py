# main.py - FastAPI app that exposes /generate and a health endpoint.
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from .rag import get_rag
from .config import settings

app = FastAPI(title="GenAI RAG API")

class Query(BaseModel):
    query: str

@app.get("/health")
def health():
    """
    Health endpoint to check app is running
    """
    return {"status": "ok"}

@app.post("/generate")
def generate(q: Query):
    """
    Accepts JSON: {"query": "your question"}
    Returns a dictionary with answer and retrieved contexts.
    """
    rag = get_rag()
    if not q.query:
        raise HTTPException(status_code=400, detail="Query required")
    result = rag.generate(q.query)
    return result
