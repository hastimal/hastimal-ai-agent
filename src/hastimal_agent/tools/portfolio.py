from __future__ import annotations

from typing import Any

from hastimal_agent.knowledge.entities import EntityIndex
from hastimal_agent.knowledge.store import KnowledgeStore

MAX_RESULTS = 50


def _matches(text: str, query: str | None) -> bool:
    if not query:
        return True
    return query.strip().lower() in text.lower()


def _clamp(items: list[dict[str, Any]], limit: int = MAX_RESULTS) -> list[dict[str, Any]]:
    bounded = max(1, min(limit, MAX_RESULTS))
    return items[:bounded]


class PortfolioTools:
    """Deterministic, read-only query tools over the public Hastimal AI knowledge base."""

    def __init__(self, store: KnowledgeStore) -> None:
        self.store = store

    def _wrap(
        self,
        *,
        items: Any,
        count: int | None = None,
        source_url: str,
        filters: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        result: dict[str, Any] = {
            "sourceUrl": source_url,
            "freshness": self.store.freshness(),
            "filtersApplied": filters or {},
            "items": items,
        }
        if count is not None:
            result["count"] = count
        return result

    def get_profile(self) -> dict[str, Any]:
        kb = self.store.get()
        return self._wrap(items=kb.profile.model_dump(), source_url="https://hastimal.com/about/")

    def get_portfolio_stats(self) -> dict[str, Any]:
        kb = self.store.get()
        return self._wrap(
            items=kb.stats.model_dump(),
            source_url="https://hastimal.com/data/knowledge.json",
        )

    def search_publications(
        self,
        query: str | None = None,
        category: str | None = None,
        status: str | None = None,
        year: int | None = None,
        limit: int = MAX_RESULTS,
    ) -> dict[str, Any]:
        kb = self.store.get()
        rows: list[dict[str, Any]] = []
        pubs = kb.publications

        def add_group(group: list[dict[str, Any]], group_cat: str, group_status: str) -> None:
            for item in group:
                if category and category.lower() != group_cat.lower():
                    continue
                if status and status.lower() != group_status.lower():
                    continue
                if year and str(year) not in str(item.get("date", "")):
                    continue
                haystack = " ".join(
                    str(item.get(k, "")) for k in ("title", "venue", "authors", "publisher")
                )
                if not _matches(haystack, query):
                    continue
                rows.append({**item, "category": group_cat, "status": group_status})

        add_group([pubs["thesis"]], "thesis", "published")
        add_group(pubs.get("ieee", []), "ieee", "published")
        add_group(pubs.get("journals", []), "journal", "published")
        add_group(pubs.get("bookChapters", []), "chapter", "published")
        add_group(pubs.get("acceptedForthcoming", []), "accepted", "accepted_forthcoming")

        return self._wrap(
            items=_clamp(rows, limit),
            count=len(rows),
            source_url="https://hastimal.com/research/",
            filters={"query": query, "category": category, "status": status, "year": year},
        )

    def get_patents(self) -> dict[str, Any]:
        kb = self.store.get()
        items = [p.model_dump() for p in kb.patents]
        return self._wrap(
            items=items,
            count=len(items),
            source_url="https://hastimal.com/research/patents/",
        )

    def get_books(self, status: str | None = None) -> dict[str, Any]:
        kb = self.store.get()
        books = kb.books
        rows: list[dict[str, Any]] = []
        for group_key in ("forthcoming", "verifiedEbooks", "corporatePublications"):
            for item in books.get(group_key, []):
                if status and status.lower() != str(item.get("status", "")).lower():
                    continue
                rows.append(item)
        return self._wrap(
            items=rows,
            count=len(rows),
            source_url="https://hastimal.com/books/",
            filters={"status": status},
        )

    def search_talks(
        self,
        query: str | None = None,
        category: str | None = None,
        year: int | None = None,
        upcoming_only: bool = False,
        limit: int = MAX_RESULTS,
    ) -> dict[str, Any]:
        kb = self.store.get()
        rows: list[dict[str, Any]] = []
        groups = [kb.talks.get("upcoming", [])]
        if not upcoming_only:
            groups.append(kb.talks.get("completed2026", []))

        for group in groups:
            for item in group:
                if category and category.lower() != str(item.get("category", "")).lower():
                    continue
                if year and str(year) not in str(item.get("date", "")):
                    continue
                haystack = " ".join(
                    str(item.get(k, "")) for k in ("title", "organizer", "location", "role")
                )
                if not _matches(haystack, query):
                    continue
                rows.append(item)

        return self._wrap(
            items=_clamp(rows, limit),
            count=len(rows),
            source_url="https://hastimal.com/talks/",
            filters={
                "query": query,
                "category": category,
                "year": year,
                "upcoming_only": upcoming_only,
            },
        )

    def get_media_and_press(
        self,
        kind: str | None = None,
        outlet: str | None = None,
    ) -> dict[str, Any]:
        kb = self.store.get()
        rows: list[dict[str, Any]] = []
        for group_key in ("appearances", "editorialPress", "expertPanels", "profiles"):
            if kind and kind.lower() != group_key.lower():
                continue
            for item in kb.media.get(group_key, []):
                if outlet and outlet.lower() not in str(item.get("outlet", "")).lower():
                    continue
                rows.append({**item, "group": group_key})
        return self._wrap(
            items=_clamp(rows),
            count=len(rows),
            source_url="https://hastimal.com/media/",
            filters={"kind": kind, "outlet": outlet},
        )

    def search_writing(
        self,
        query: str | None = None,
        platform: str | None = None,
        topic: str | None = None,
        limit: int = MAX_RESULTS,
    ) -> dict[str, Any]:
        kb = self.store.get()
        rows: list[dict[str, Any]] = []
        for item in kb.articles:
            if platform and platform.lower() != str(item.get("platform", "")).lower():
                continue
            if topic and topic.lower() not in str(item.get("topic", "")).lower():
                continue
            haystack = " ".join(str(item.get(k, "")) for k in ("title", "topic", "platform"))
            if not _matches(haystack, query):
                continue
            rows.append(item)
        return self._wrap(
            items=_clamp(rows, limit),
            count=len(rows),
            source_url="https://hastimal.com/writing/",
            filters={"query": query, "platform": platform, "topic": topic},
        )

    def get_projects(self, theme: str | None = None) -> dict[str, Any]:
        kb = self.store.get()
        repos = kb.projects.get("repositories", [])
        if theme:
            repos = [r for r in repos if theme.lower() in str(r.get("theme", "")).lower()]
        return self._wrap(
            items=repos,
            count=len(repos),
            source_url="https://hastimal.com/projects/",
            filters={"theme": theme},
        )

    def get_open_source_contributions(
        self,
        merged_only: bool = False,
        org: str | None = None,
    ) -> dict[str, Any]:
        kb = self.store.get()
        items = kb.projects.get("upstreamContributions", [])
        if merged_only:
            items = [c for c in items if c.get("isMerged") is True]
        if org:
            items = [c for c in items if org.lower() in str(c.get("org", "")).lower()]
        return self._wrap(
            items=items,
            count=len(items),
            source_url="https://hastimal.com/projects/",
            filters={"merged_only": merged_only, "org": org},
        )

    def get_credentials(
        self,
        provider: str | None = None,
        include_roadmap: bool = True,
    ) -> dict[str, Any]:
        kb = self.store.get()
        groups = [g.model_dump() for g in kb.credentials.earnedByProvider]
        if provider:
            groups = [g for g in groups if provider.lower() in g["provider"].lower()]
        earned_count = sum(g["count"] for g in groups)
        data: dict[str, Any] = {
            "credlyProfileUrl": kb.credentials.credlyProfileUrl,
            "highlights": kb.credentials.highlights,
            "earnedByProvider": groups,
            "earnedCount": earned_count,
            "memberships": kb.credentials.memberships,
        }
        if include_roadmap:
            data["roadmap"] = [r.model_dump() for r in kb.credentials.roadmap]
        return self._wrap(
            items=data,
            count=earned_count,
            source_url="https://hastimal.com/credentials/",
            filters={"provider": provider, "include_roadmap": include_roadmap},
        )

    def get_community_and_judging(self, section: str | None = None) -> dict[str, Any]:
        kb = self.store.get()
        data = kb.community
        if section:
            if section not in data:
                return self._wrap(
                    items=[],
                    count=0,
                    source_url="https://hastimal.com/community/",
                    filters={"section": section},
                )
            return self._wrap(
                items=data[section],
                count=len(data[section]) if isinstance(data[section], list) else 1,
                source_url="https://hastimal.com/community/",
                filters={"section": section},
            )
        return self._wrap(
            items=data,
            source_url="https://hastimal.com/community/",
        )

    def get_expertise(self, area: str | None = None) -> dict[str, Any]:
        kb = self.store.get()
        items = kb.expertise
        if area:
            items = [e for e in items if area.lower() in str(e.get("title", "")).lower()]
        return self._wrap(
            items=items,
            count=len(items),
            source_url="https://hastimal.com/expertise/",
            filters={"area": area},
        )

    def search_portfolio(self, query: str, limit: int = 20) -> dict[str, Any]:
        q = query.strip()
        if not q:
            return self._wrap(items=[], count=0, source_url="https://hastimal.com/")
        hits: list[dict[str, Any]] = []
        for item in self.search_publications(query=q, limit=10)["items"]:
            hits.append({"section": "publications", **item})
        for item in self.search_talks(query=q, limit=10)["items"]:
            hits.append({"section": "talks", **item})
        for item in self.search_writing(query=q, limit=10)["items"]:
            hits.append({"section": "writing", **item})
        for item in self.get_projects()["items"]:
            if _matches(f"{item.get('name', '')} {item.get('summary', '')}", q):
                hits.append({"section": "projects", **item})
        for item in self.get_patents()["items"]:
            if _matches(f"{item.get('title', '')} {item.get('number', '')}", q):
                hits.append({"section": "patents", **item})
        return self._wrap(
            items=_clamp(hits, limit),
            count=len(hits),
            source_url="https://hastimal.com/",
            filters={"query": q},
        )

    def search_entities(
        self,
        query: str,
        kind: str | None = None,
        limit: int = 10,
    ) -> dict[str, Any]:
        kb = self.store.get()
        idx = EntityIndex(kb)
        matches = idx.search(query, kind=kind, limit=limit)
        return self._wrap(
            items=matches,
            count=len(matches),
            source_url="https://hastimal.com/",
            filters={"query": query, "kind": kind},
        )
