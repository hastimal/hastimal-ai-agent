from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Mount, Route

from hastimal_agent.agent.assistant import HastimalAIAssistant
from hastimal_agent.knowledge.loader import KnowledgeLoadError
from hastimal_agent.knowledge.store import KnowledgeStore
from hastimal_agent.tools.portfolio import PortfolioTools

DEFAULT_FIXTURE = Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "knowledge.json"


def create_store() -> KnowledgeStore:
    fallback = os.getenv("KNOWLEDGE_FALLBACK_PATH", str(DEFAULT_FIXTURE))
    store = KnowledgeStore(fallback_path=fallback if Path(fallback).is_file() else None)
    try:
        store.get()
    except KnowledgeLoadError:
        if Path(fallback).is_file():
            store.load_local(fallback)
    return store


DEFAULT_ALLOWED_HOSTS = (
    "hastimal-ai-agent-952420409627.us-central1.run.app",
    "hastimal-ai-agent-952420409627.us-central1.run.app:*",
    "127.0.0.1:*",
    "localhost:*",
    "[::1]:*",
)


def build_transport_security() -> TransportSecuritySettings:
    raw_hosts = os.getenv("MCP_ALLOWED_HOSTS", "")
    hosts = [h.strip() for h in raw_hosts.split(",") if h.strip()] or list(DEFAULT_ALLOWED_HOSTS)
    raw_origins = os.getenv(
        "ALLOWED_ORIGINS", "https://hastimal.com,https://hastimal.github.io"
    )
    origins = [o.strip() for o in raw_origins.split(",") if o.strip()]
    return TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=hosts,
        allowed_origins=origins,
    )


store = create_store()
portfolio = PortfolioTools(store)
assistant = HastimalAIAssistant(store)
mcp = FastMCP(
    "Hastimal AI Portfolio MCP",
    stateless_http=True,
    transport_security=build_transport_security(),
)


@mcp.tool()
def get_profile() -> dict[str, Any]:
    """Get Hastimal Jangid's public profile, tagline, roles, ventures, and social links."""
    return portfolio.get_profile()


@mcp.tool()
def get_portfolio_stats() -> dict[str, Any]:
    """Get deterministic counts across all public portfolio categories."""
    return portfolio.get_portfolio_stats()


@mcp.tool()
def search_publications(
    query: str | None = None,
    category: str | None = None,
    status: str | None = None,
    year: int | None = None,
    limit: int = 50,
) -> dict[str, Any]:
    """Search IEEE papers, journals, book chapters, thesis, and accepted forthcoming research."""
    return portfolio.search_publications(
        query=query, category=category, status=status, year=year, limit=limit
    )


@mcp.tool()
def get_patents() -> dict[str, Any]:
    """Get official US and German patent filings with exact statuses and inventor lists."""
    return portfolio.get_patents()


@mcp.tool()
def get_books(status: str | None = None) -> dict[str, Any]:
    """Get forthcoming books, verified authored eBooks, and corporate publications."""
    return portfolio.get_books(status=status)


@mcp.tool()
def search_talks(
    query: str | None = None,
    category: str | None = None,
    year: int | None = None,
    upcoming_only: bool = False,
    limit: int = 50,
) -> dict[str, Any]:
    """Search upcoming 2027 and completed 2026 speaking engagements and keynotes."""
    return portfolio.search_talks(
        query=query, category=category, year=year, upcoming_only=upcoming_only, limit=limit
    )


@mcp.tool()
def get_media_and_press(kind: str | None = None, outlet: str | None = None) -> dict[str, Any]:
    """Get TV/video interviews, editorial press, expert panels, and official profiles."""
    return portfolio.get_media_and_press(kind=kind, outlet=outlet)


@mcp.tool()
def search_writing(
    query: str | None = None,
    platform: str | None = None,
    topic: str | None = None,
    limit: int = 50,
) -> dict[str, Any]:
    """Search external articles across Forbes, AWS, DEV, Medium, HackerNoon, and more."""
    return portfolio.search_writing(query=query, platform=platform, topic=topic, limit=limit)


@mcp.tool()
def get_projects(theme: str | None = None) -> dict[str, Any]:
    """Get licensed public open-source repositories, optionally filtered by theme."""
    return portfolio.get_projects(theme=theme)


@mcp.tool()
def get_open_source_contributions(
    merged_only: bool = False, org: str | None = None
) -> dict[str, Any]:
    """Get upstream open-source PRs, issues, and reviews (merged vs open clearly flagged)."""
    return portfolio.get_open_source_contributions(merged_only=merged_only, org=org)


@mcp.tool()
def get_credentials(
    provider: str | None = None, include_roadmap: bool = True
) -> dict[str, Any]:
    """Get earned certifications by provider, highlights, memberships, and roadmap."""
    return portfolio.get_credentials(provider=provider, include_roadmap=include_roadmap)


@mcp.tool()
def get_community_and_judging(section: str | None = None) -> dict[str, Any]:
    """Get community leadership, aggregate peer review, judging, and mentoring."""
    return portfolio.get_community_and_judging(section=section)


@mcp.tool()
def get_expertise(area: str | None = None) -> dict[str, Any]:
    """Get structured technical expertise areas, competencies, and technologies."""
    return portfolio.get_expertise(area=area)


@mcp.tool()
def search_portfolio(query: str, limit: int = 20) -> dict[str, Any]:
    """Cross-section keyword search across publications, talks, writing, projects, and patents."""
    return portfolio.search_portfolio(query=query, limit=limit)


@mcp.tool()
def search_entities(
    query: str, kind: str | None = None, limit: int = 10
) -> dict[str, Any]:
    """Look up co-inventors, co-authors, ventures, organizers, and organizations."""
    return portfolio.search_entities(query=query, kind=kind, limit=limit)


async def health(_request: Request) -> JSONResponse:
    return JSONResponse({"status": "ok", "service": "hastimal-ai-agent"})


async def ready(_request: Request) -> JSONResponse:
    status_code = 200 if store.is_ready else 503
    return JSONResponse(
        {"ready": store.is_ready, "freshness": store.freshness()},
        status_code=status_code,
    )


async def chat(request: Request) -> JSONResponse:
    try:
        body = await request.json()
    except ValueError:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)
    question = body.get("question") or body.get("message") or ""
    session_id = str(body.get("sessionId") or "default")[:64]
    if not isinstance(question, str) or len(question) > 1000:
        return JSONResponse({"error": "Question must be a string <= 1000 chars"}, status_code=400)
    det = assistant.answer(question)
    if det["metrics"]["mode"] == "guardrail":
        return JSONResponse(det)
    from hastimal_agent.agent.adk_agent import adk_credentials_configured, run_adk_turn

    if adk_credentials_configured() and body.get("useAdk", True):
        import time

        t0 = time.perf_counter()
        try:
            res = await run_adk_turn(question, store=store, session_id=session_id)
            if res.get("text"):
                det["answer"] = res["text"]
                det["metrics"]["mode"] = "adk_gemini"
                det["metrics"]["model"] = res["model"]
                det["metrics"]["modelCalls"] = res["modelCalls"]
                det["metrics"]["promptTokens"] = res["promptTokens"]
                det["metrics"]["outputTokens"] = res["outputTokens"]
                det["metrics"]["tools"] = res.get("toolCalls", [])
                det["metrics"]["toolCalls"] = len(res.get("toolCalls", []))
                det["metrics"]["latencyMs"] = round((time.perf_counter() - t0) * 1000, 2)
        except Exception as exc:  # noqa: BLE001 - graceful fallback on any provider/ADK error
            det["metrics"]["mode"] = "fallback_deterministic"
            det["metrics"]["fallbackReason"] = type(exc).__name__
    return JSONResponse(det)


def build_app() -> Starlette:
    mcp_app = mcp.streamable_http_app()
    raw_origins = os.getenv(
        "ALLOWED_ORIGINS", "https://hastimal.com,https://hastimal.github.io"
    )
    origins = [o.strip() for o in raw_origins.split(",") if o.strip()]
    return Starlette(
        routes=[
            Route("/health", health),
            Route("/ready", ready),
            Route("/chat", chat, methods=["POST"]),
            Mount("/", app=mcp_app),
        ],
        middleware=[
            Middleware(
                CORSMiddleware,
                allow_origins=origins,
                allow_methods=["GET", "POST", "OPTIONS"],
                allow_headers=["Content-Type", "Accept"],
            )
        ],
        lifespan=mcp_app.router.lifespan_context,
    )


app = build_app()
