CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE IF NOT EXISTS research_documents (
    evidence_id text PRIMARY KEY,
    source text NOT NULL,
    observed_at timestamptz NOT NULL,
    body text NOT NULL,
    permitted boolean NOT NULL DEFAULT false,
    dataset text NOT NULL CHECK (dataset IN ('synthetic_methodology')),
    embedding_model text NOT NULL CHECK (embedding_model = 'token-hash-v1-64'),
    embedding vector(64) NOT NULL
);
CREATE INDEX IF NOT EXISTS research_documents_time_idx ON research_documents (dataset, observed_at) WHERE permitted;
