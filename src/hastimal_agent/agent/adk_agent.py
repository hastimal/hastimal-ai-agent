from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from hastimal_agent.agent.assistant import SYSTEM_INSTRUCTION
from hastimal_agent.knowledge.store import KnowledgeStore
from hastimal_agent.tools.portfolio import PortfolioTools

DEFAULT_FIXTURE = Path(__file__).resolve().parents[3] / "tests" / "fixtures" / "knowledge.json"
DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

_SESSION_SERVICE: Any = None


def _get_session_service() -> Any:
    global _SESSION_SERVICE
    if _SESSION_SERVICE is None:
        from google.adk.sessions import InMemorySessionService  # type: ignore[import-untyped]

        _SESSION_SERVICE = InMemorySessionService()
    return _SESSION_SERVICE


def adk_credentials_configured() -> bool:
    return bool(
        os.getenv("GOOGLE_API_KEY")
        or os.getenv("GOOGLE_GENAI_USE_VERTEXAI", "").lower() == "true"
    )


def build_adk_agent(store: KnowledgeStore | None = None) -> Any:
    """Create the real Google ADK Agent (`hastimal_ai`) with all 14 read-only tools."""
    from google.adk.agents import Agent  # type: ignore[import-untyped]

    if store is None:
        store = KnowledgeStore(
            fallback_path=DEFAULT_FIXTURE if DEFAULT_FIXTURE.is_file() else None
        )
        store.load_local(DEFAULT_FIXTURE)

    tools = PortfolioTools(store)
    return Agent(
        name="hastimal_ai",
        model=os.getenv("GEMINI_MODEL", DEFAULT_MODEL),
        description="Evidence-grounded personal knowledge agent for hastimal.com.",
        instruction=SYSTEM_INSTRUCTION,
        tools=[
            tools.get_profile,
            tools.get_portfolio_stats,
            tools.search_publications,
            tools.get_patents,
            tools.get_books,
            tools.search_talks,
            tools.get_media_and_press,
            tools.search_writing,
            tools.get_projects,
            tools.get_open_source_contributions,
            tools.get_credentials,
            tools.get_community_and_judging,
            tools.get_expertise,
            tools.search_portfolio,
            tools.search_entities,
        ],
    )


async def run_adk_turn(
    question: str,
    *,
    store: KnowledgeStore,
    session_id: str = "default",
    user_id: str = "public",
) -> dict[str, Any]:
    """Execute one multi-turn conversation step via ADK Runner + persistent session service."""
    from google.adk.runners import Runner  # type: ignore[import-untyped]
    from google.genai import types  # type: ignore[import-untyped]

    session_service = _get_session_service()
    existing = await session_service.get_session(
        app_name="hastimal_ai", user_id=user_id, session_id=session_id
    )
    if existing is None:
        await session_service.create_session(
            app_name="hastimal_ai", user_id=user_id, session_id=session_id
        )

    runner = Runner(
        agent=build_adk_agent(store),
        app_name="hastimal_ai",
        session_service=session_service,
    )
    content = types.Content(role="user", parts=[types.Part.from_text(text=question)])
    final_text = ""
    model_calls = 0
    prompt_tokens = 0
    output_tokens = 0
    tool_calls: list[str] = []

    async for event in runner.run_async(
        user_id=user_id, session_id=session_id, new_message=content
    ):
        get_fcs = getattr(event, "get_function_calls", None)
        if callable(get_fcs):
            for fc in get_fcs() or []:
                name = getattr(fc, "name", None)
                if name:
                    tool_calls.append(name)
        usage = getattr(event, "usage_metadata", None)
        if usage is not None:
            model_calls += 1
            prompt_tokens += int(getattr(usage, "prompt_token_count", 0) or 0)
            output_tokens += int(getattr(usage, "candidates_token_count", 0) or 0)
        if event.is_final_response() and event.content and event.content.parts:
            final_text = "".join(
                p.text for p in event.content.parts if getattr(p, "text", None)
            )

    return {
        "text": final_text,
        "model": os.getenv("GEMINI_MODEL", DEFAULT_MODEL),
        "modelCalls": model_calls or (1 if final_text else 0),
        "promptTokens": prompt_tokens,
        "outputTokens": output_tokens,
        "toolCalls": tool_calls,
    }


def get_root_agent() -> Any:
    """Entrypoint for `adk web`."""
    return build_adk_agent()
