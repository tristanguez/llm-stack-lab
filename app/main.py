"""Minimal RAG service: ingest markdown files, retrieve, answer with sources.

Deliberately small: the subject of this lab is operating the stack, not RAG quality.
"""
import logging
import os
import time
import uuid
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException
from opentelemetry import metrics, trace
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from pydantic import BaseModel, Field
from qdrant_client import QdrantClient, models

import telemetry

telemetry.setup()
log = logging.getLogger("rag")
tracer = trace.get_tracer("rag")
meter = metrics.get_meter("rag")

COLLECTION = "corpus"
CORPUS_DIR = Path(os.getenv("CORPUS_DIR", "/corpus"))
CHUNK_CHARS = 800

BUCKETS = [0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10, 30, 60, 120]
stage_seconds = meter.create_histogram(
    "rag.stage.duration", unit="s", explicit_bucket_boundaries_advisory=BUCKETS,
    description="Duration of each RAG stage (embed, search, generate)")
answers = meter.create_counter("rag.answers", description="Questions handled, by outcome")

HTTPXClientInstrumentor().instrument()
gateway = httpx.Client(
    base_url=os.environ["LITELLM_URL"],
    headers={"Authorization": f"Bearer {os.environ['LITELLM_KEY']}"},
    timeout=120)
qdrant = QdrantClient(url=os.environ["QDRANT_URL"], timeout=10, check_compatibility=False)

app = FastAPI(title="rag-api")


class Stage:
    """Time a stage as both a span and a histogram sample, including when it fails."""

    def __init__(self, name: str):
        self.name = name

    def __enter__(self):
        self._cm = tracer.start_as_current_span(f"rag.{self.name}")
        self.span = self._cm.__enter__()
        self._start = time.perf_counter()
        return self.span

    def __exit__(self, exc_type, exc, tb):
        stage_seconds.record(
            time.perf_counter() - self._start,
            {"stage": self.name, "outcome": "error" if exc_type else "ok"})
        return self._cm.__exit__(exc_type, exc, tb)


def embed(texts: list[str]) -> list[list[float]]:
    r = gateway.post("/v1/embeddings", json={"model": "embed", "input": texts})
    r.raise_for_status()
    return [d["embedding"] for d in sorted(r.json()["data"], key=lambda d: d["index"])]


def chunks(text: str) -> list[str]:
    """Pack whole paragraphs into chunks of roughly CHUNK_CHARS."""
    out, current = [], ""
    for para in (p.strip() for p in text.split("\n\n")):
        if not para:
            continue
        if current and len(current) + len(para) > CHUNK_CHARS:
            out.append(current)
            current = ""
        current = f"{current}\n\n{para}".strip()
    return out + [current] if current else out


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    model: str = Field(default="chat", pattern="^(chat|chat-small)$")
    top_k: int = Field(default=3, ge=1, le=10)


@app.get("/healthz")
def healthz():
    """Liveness only: does not check dependencies on purpose (see chantier E)."""
    return {"status": "ok"}


@app.post("/ingest")
def ingest():
    """Rebuild the collection from the corpus directory."""
    docs = [(p.name, c) for p in sorted(CORPUS_DIR.glob("*.md")) for c in chunks(p.read_text("utf-8"))]
    if not docs:
        raise HTTPException(400, "corpus is empty")
    vectors = embed([c for _, c in docs])
    if qdrant.collection_exists(COLLECTION):
        qdrant.delete_collection(COLLECTION)
    qdrant.create_collection(COLLECTION, vectors_config=models.VectorParams(
        size=len(vectors[0]), distance=models.Distance.COSINE))
    qdrant.upsert(COLLECTION, wait=True, points=[
        models.PointStruct(id=str(uuid.uuid4()), vector=v, payload={"source": s, "text": t})
        for (s, t), v in zip(docs, vectors)])
    log.info("corpus ingested", extra={"fields": {"chunks": len(docs), "dimensions": len(vectors[0])}})
    return {"chunks": len(docs), "dimensions": len(vectors[0])}


@app.post("/ask")
def ask(q: Question):
    stage = "embed"
    try:
        with Stage("embed"):
            vector = embed([q.question])[0]
        stage = "search"
        with Stage("search") as span:
            hits = qdrant.query_points(COLLECTION, query=vector, limit=q.top_k).points
            span.set_attribute("rag.hits", len(hits))
        stage = "generate"
        with Stage("generate"):
            context = "\n\n".join(f"[{h.payload['source']}]\n{h.payload['text']}" for h in hits)
            r = gateway.post("/v1/chat/completions", json={
                "model": q.model,
                "temperature": 0,
                "reasoning_effort": "none",
                "messages": [
                    {"role": "system", "content":
                        "Answer only from the context, in the language of the question. "
                        "If the context does not contain the answer, say so.\n\n" + context},
                    {"role": "user", "content": q.question}]})
            r.raise_for_status()
            body = r.json()
    except Exception as exc:
        answers.add(1, {"outcome": "error", "stage": stage, "model": q.model})
        log.error("ask failed", exc_info=exc, extra={"fields": {"stage": stage, "model": q.model}})
        raise HTTPException(502, f"stage '{stage}' failed") from exc

    answers.add(1, {"outcome": "ok", "stage": "done", "model": q.model})
    log.info("ask answered", extra={"fields": {
        "model": q.model, "hits": len(hits), "tokens": body.get("usage", {}).get("total_tokens")}})
    return {
        "answer": body["choices"][0]["message"]["content"],
        "sources": sorted({h.payload["source"] for h in hits}),
        "trace_id": trace.format_trace_id(trace.get_current_span().get_span_context().trace_id)}


FastAPIInstrumentor.instrument_app(app, excluded_urls="healthz")
