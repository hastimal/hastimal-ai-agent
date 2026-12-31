# Hastimal AI — Personal Knowledge Agent & Remote MCP Server

An evidence-grounded personal knowledge agent and remote MCP server powered by Gemini, Google ADK, Docker, and Google Cloud Run.

## Status: Milestone 1 Complete (Knowledge Foundation)

- **Source of Truth**: `https://hastimal.com/data/knowledge.json` (generated from `hastimal/hastimal.github.io` `src/data/*.ts`)
- **Current Scope**: Typed Pydantic schema models, safe JSON loader with version/freshness tracking, offline unit tests, Dockerfile scaffold, and CI.
- **Not Yet Implemented (Future Milestones)**: MCP server (Streamable HTTP), Google ADK + Gemini Vertex AI agent, FastAPI chat endpoint, Cloud Run deployment.

## Local Development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```
