"""ADK Web discovery entrypoint (requires `pip install -e '.[adk]'`)."""

from hastimal_agent.agent.adk_agent import get_root_agent

__all__ = ["get_root_agent"]
