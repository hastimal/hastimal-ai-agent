from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

import httpx
from pydantic import ValidationError

from hastimal_agent.models.knowledge import KnowledgeBase

DEFAULT_KNOWLEDGE_URL = "https://hastimal.com/data/knowledge.json"

BANNED_PATTERNS = (
    re.compile(r"mail\.google\.com", re.IGNORECASE),
    re.compile(r"drive\.google\.com", re.IGNORECASE),
    re.compile(r"utm_source=", re.IGNORECASE),
    re.compile(r"pending payment", re.IGNORECASE),
    re.compile(r"Usha Mam", re.IGNORECASE),
    re.compile(r"DIB-D-", re.IGNORECASE),
    re.compile(r"MEX-D-", re.IGNORECASE),
    re.compile(r"EAAI-25", re.IGNORECASE),
    re.compile(r"CAIS-D-", re.IGNORECASE),
)


class KnowledgeLoadError(RuntimeError):
    """Raised when public knowledge JSON cannot be loaded or fails validation."""


class KnowledgeLoader:
    """Loads, sanitizes, and validates the public knowledge JSON."""

    @staticmethod
    def _check_privacy(raw_text: str) -> None:
        for pattern in BANNED_PATTERNS:
            if pattern.search(raw_text):
                raise KnowledgeLoadError(f"Privacy check failed: matched {pattern.pattern}")

    @classmethod
    def parse(cls, raw_text: str) -> KnowledgeBase:
        cls._check_privacy(raw_text)
        try:
            payload: Any = json.loads(raw_text)
            return KnowledgeBase.model_validate(payload)
        except (json.JSONDecodeError, ValidationError) as exc:
            raise KnowledgeLoadError(f"Invalid knowledge JSON: {exc}") from exc

    @classmethod
    def from_file(cls, path: str | Path) -> KnowledgeBase:
        file_path = Path(path)
        if not file_path.is_file():
            raise KnowledgeLoadError(f"Knowledge file not found: {file_path}")
        return cls.parse(file_path.read_text(encoding="utf-8"))

    @classmethod
    def from_url(
        cls,
        url: str | None = None,
        *,
        timeout: float = 10.0,
        fallback_path: str | Path | None = None,
    ) -> KnowledgeBase:
        target = url or os.getenv("KNOWLEDGE_SOURCE_URL", DEFAULT_KNOWLEDGE_URL)
        try:
            resp = httpx.get(target, timeout=timeout, follow_redirects=True)
            resp.raise_for_status()
            return cls.parse(resp.text)
        except (httpx.HTTPError, KnowledgeLoadError) as exc:
            if fallback_path is not None:
                return cls.from_file(fallback_path)
            raise KnowledgeLoadError(f"Failed to load knowledge from {target}: {exc}") from exc
