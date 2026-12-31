# Architecture Overview

`hastimal-ai-agent` consumes the sanitized public knowledge base published by `hastimal/hastimal.github.io` at `https://hastimal.com/data/knowledge.json`.

- **Milestone 1 (Complete)**: Typed Pydantic models (`hastimal_agent.models`), safe loader with privacy checks (`hastimal_agent.knowledge`), offline fixture tests, Dockerfile scaffold, and CI.
- **Milestone 2 (Planned)**: Deterministic read-only query tools and remote MCP server (Streamable HTTP).
- **Milestone 3 (Planned)**: Google ADK + Gemini via Vertex AI agent and FastAPI chat endpoint.
- **Milestone 4 (Planned)**: Google Cloud Run deployment with IAM, rate limits, and billing guardrails.
