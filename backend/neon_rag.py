"""Optional Neon pgvector methodology store. No user CSV, credentials or broker information are written.
Token-hash embeddings are a transparent lexical demo, not a pretrained semantic model.
"""
from datetime import datetime
from hashlib import sha256
from math import sqrt
import os
from .rag import tokens, demo_context

DIM = 64
MODEL = "token-hash-v1-64"
QUERY = "SELECT evidence_id, source, observed_at, body, 1-(embedding <=> %s::vector) AS similarity FROM research_documents WHERE permitted AND dataset='synthetic_methodology' AND embedding_model=%s AND observed_at <= %s AND (embedding <=> %s::vector) < 1 ORDER BY embedding <=> %s::vector, evidence_id LIMIT %s"

def embedding(text):
    result = [0.0] * DIM
    for token in tokens(text):
        position = int.from_bytes(sha256(token.encode()).digest()[:8], "big") % DIM
        result[position] += 1.0
    norm = sqrt(sum(x*x for x in result))
    return [x/norm for x in result] if norm else result

def literal(values):
    return "[" + ",".join(f"{x:.9g}" for x in values) + "]"

def retrieve_neon(query, as_of, *, dsn=None, k=3):
    """Query only permitted, timestamp-qualified synthetic methodology corpus."""
    cutoff = datetime.fromisoformat(as_of)
    if cutoff.tzinfo is None:
        raise ValueError("as_of must be timezone-aware")
    dsn = dsn or os.getenv("AGENTIC_NEON_DATABASE_URL")
    if not dsn:
        return {"status": "NOT_CONFIGURED", "evidence": []}
    if not any(embedding(query)):
        return {"status": "EMPTY_QUERY", "evidence": []}
    try:
        import psycopg
        from psycopg.rows import dict_row
        vec = literal(embedding(query))
        with psycopg.connect(dsn, connect_timeout=5, options="-c statement_timeout=5000 -c default_transaction_read_only=on", row_factory=dict_row) as conn:
            if conn.info.dbname != "agentic_trading":
                return {"status": "WRONG_DATABASE", "evidence": []}
            rows = conn.execute(QUERY, (vec, MODEL, cutoff, vec, vec, min(max(1,k),10))).fetchall()
        return {"status": "ACTIVE_SYNTHETIC_PGVECTOR", "evidence": [
            {"evidence_id": row["evidence_id"], "source": row["source"], "observed_at": row["observed_at"].isoformat(), "text": row["body"], "relevance_score": round(float(row["similarity"]),6)} for row in rows]}
    except Exception as exc:
        return {"status": "UNAVAILABLE", "reason": type(exc).__name__, "evidence": []}

def seed_rows():
    # Fabricated demonstration timestamps for our own methodology corpus; not historical news.
    return [(d.id, "Synthetic methodology fixture (not historical publication)", d.observed_at, d.text, MODEL, literal(embedding(d.text))) for d in demo_context("2000-01-01T00:00:00+00:00")]
