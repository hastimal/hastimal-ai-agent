FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    KNOWLEDGE_FALLBACK_PATH=/app/data/knowledge.json

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src/ ./src/
COPY tests/fixtures/knowledge.json ./data/knowledge.json

RUN pip install --no-cache-dir ".[adk]" && \
    adduser --disabled-password --gecos "" appuser && \
    chown -R appuser:appuser /app

USER appuser

EXPOSE 8080

CMD ["uvicorn", "hastimal_agent.mcp_server:app", "--host", "0.0.0.0", "--port", "8080"]
