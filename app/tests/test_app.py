# test_app.py - a tiny pytest to validate the generate flow (unit level)
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

def test_generate_empty():
    r = client.post("/generate", json={"query": ""})
    assert r.status_code == 400

def test_generate_sample():
    # This test uses the running app; by default the RAG index is empty and returns an answer template
    r = client.post("/generate", json={"query": "hello world"})
    assert r.status_code == 200
    body = r.json()
    assert "answer" in body
    assert body["query"] == "hello world"
