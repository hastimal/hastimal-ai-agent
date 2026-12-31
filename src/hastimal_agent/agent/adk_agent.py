from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from hastimal_agent.agent.assistant import SYSTEM_INSTRUCTION
from hastimal_agent.knowledge.store import KnowledgeStore
from hastimal_agent.tools.portfolio import PortfolioTools

DEFAULT_FIXTURE = Path(__file__).resolve().parents[3] / "tests" / "fixtures" / "knowledge.json"
DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")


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
        ],
    )


def get_root_agent() -> Any:
    """Entrypoint for `adk web`."""
    return build_adk_agent()
