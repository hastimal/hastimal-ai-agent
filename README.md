# Hastimal AI — Personal Knowledge Agent & Remote MCP Server

An evidence-grounded personal knowledge agent and remote MCP server powered by Gemini, Google ADK, Docker, and Google Cloud Run.

## Status: Milestone 2 (Deterministic Tools & Remote MCP Server)

- **Source of Truth**: `https://hastimal.com/data/knowledge.json`
- **MCP Endpoint**: `/mcp` (Streamable HTTP via official Python MCP SDK)
- **Health Probes**: `/health`, `/ready`
- **Read-Only Tools**: 14 typed deterministic query tools in `hastimal_agent.tools.portfolio`.

## Local Development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
ruff check src tests
pytest -v
uvicorn hastimal_agent.mcp_server:app --host 127.0.0.1 --port 8080
```
