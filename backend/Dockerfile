FROM node:24-bookworm-slim AS neon-bridge
WORKDIR /bridge
COPY backend/neon_http/package*.json ./
RUN npm ci --no-audit --no-fund
FROM python:3.12-slim-bookworm
WORKDIR /app
COPY backend/requirements.txt backend/requirements-research.txt /app/
RUN pip install --no-cache-dir -r requirements.txt -r requirements-research.txt && useradd -r -u 10001 paper
COPY backend /app/backend
COPY --from=neon-bridge /usr/local/bin/node /usr/local/bin/node
COPY --from=neon-bridge /bridge/node_modules /app/backend/neon_http/node_modules
RUN mkdir -p /app/data && chown -R paper /app/data
USER paper
ENV PAPER_DB=/app/data/paper.db PYTHONUNBUFFERED=1 LANGSMITH_TRACING=false LANGCHAIN_TRACING_V2=false
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health', timeout=2)"
CMD ["uvicorn","backend.api:app","--host","0.0.0.0","--port","8000"]
