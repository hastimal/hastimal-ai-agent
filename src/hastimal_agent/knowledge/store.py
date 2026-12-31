from __future__ import annotations

import os
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from hastimal_agent.knowledge.loader import (
    DEFAULT_KNOWLEDGE_URL,
    KnowledgeLoader,
    KnowledgeLoadError,
)
from hastimal_agent.models.knowledge import KnowledgeBase


class KnowledgeStore:
    """Thread-safe TTL-cached knowledge store with last-known-good fallback."""

    def __init__(
        self,
        *,
        source_url: str | None = None,
        fallback_path: str | Path | None = None,
        cache_ttl_seconds: int | None = None,
    ) -> None:
        self.source_url = source_url or os.getenv("KNOWLEDGE_SOURCE_URL", DEFAULT_KNOWLEDGE_URL)
        self.fallback_path = Path(fallback_path) if fallback_path else None
        self.cache_ttl_seconds = (
            cache_ttl_seconds
            if cache_ttl_seconds is not None
            else int(os.getenv("KNOWLEDGE_CACHE_TTL_SECONDS", "3600"))
        )
        self._kb: KnowledgeBase | None = None
        self._loaded_at: float = 0.0
        self._last_refreshed_iso: str | None = None
        self._is_stale: bool = False
        self._source: str = "unloaded"

    def get(self, *, force_refresh: bool = False) -> KnowledgeBase:
        now = time.monotonic()
        expired = self._kb is None or (now - self._loaded_at) >= self.cache_ttl_seconds
        if not force_refresh and not expired and self._kb is not None:
            return self._kb
        return self.refresh()

    def refresh(self) -> KnowledgeBase:
        try:
            kb = KnowledgeLoader.from_url(self.source_url)
            self._kb = kb
            self._loaded_at = time.monotonic()
            self._last_refreshed_iso = datetime.now(UTC).isoformat()
            self._is_stale = False
            self._source = self.source_url
            return kb
        except KnowledgeLoadError:
            if self._kb is not None:
                self._is_stale = True
                return self._kb
            if self.fallback_path is not None and self.fallback_path.is_file():
                kb = KnowledgeLoader.from_file(self.fallback_path)
                self._kb = kb
                self._loaded_at = time.monotonic()
                self._last_refreshed_iso = datetime.now(UTC).isoformat()
                self._is_stale = True
                self._source = str(self.fallback_path)
                return kb
            raise

    def load_local(self, path: str | Path) -> KnowledgeBase:
        kb = KnowledgeLoader.from_file(path)
        self._kb = kb
        self._loaded_at = time.monotonic()
        self._last_refreshed_iso = datetime.now(UTC).isoformat()
        self._is_stale = False
        self._source = str(path)
        return kb

    @property
    def is_ready(self) -> bool:
        return self._kb is not None

    def freshness(self) -> dict[str, Any]:
        return {
            "source": self._source,
            "schemaVersion": self._kb.schemaVersion if self._kb else None,
            "sourceCommit": self._kb.sourceCommit if self._kb else None,
            "generatedAt": self._kb.generatedAt if self._kb else None,
            "lastRefreshedAt": self._last_refreshed_iso,
            "isStale": self._is_stale,
            "cacheTtlSeconds": self.cache_ttl_seconds,
        }
