FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src/ ./src/
COPY tests/fixtures/knowledge.json ./data/knowledge.json

RUN pip install --no-cache-dir . && \
    adduser --disabled-password --gecos "" appuser && \
    chown -R appuser:appuser /app

USER appuser

CMD ["python", "-c", "from hastimal_agent.knowledge.loader import KnowledgeLoader; print(KnowledgeLoader.from_file('data/knowledge.json').stats.model_dump())"]
