from __future__ import annotations

import re
from dataclasses import dataclass, field

from hastimal_agent.models.knowledge import KnowledgeBase


@dataclass
class EntityRecord:
    name: str
    kind: str  # "person" | "organization"
    roles: set[str] = field(default_factory=set)
    related: list[dict[str, str]] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return {
            "name": self.name,
            "kind": self.kind,
            "roles": sorted(self.roles),
            "relatedCount": len(self.related),
            "related": self.related[:15],
        }


def _normalize_person(raw: str) -> str:
    s = re.sub(r"\s+", " ", raw.strip())
    if "," in s:
        parts = [p.strip() for p in s.split(",")]
        if len(parts) >= 2 and parts[0] and parts[1]:
            return f"{parts[1]} {parts[0]}"
    return s


def _split_people(raw: str) -> list[str]:
    if not raw:
        return []
    sep = ";" if ";" in raw else ","
    out: list[str] = []
    for part in raw.split(sep):
        cleaned = _normalize_person(part)
        if len(cleaned) >= 3:
            out.append(cleaned)
    return out


class EntityIndex:
    """Lightweight deterministic in-memory index built directly from KnowledgeBase."""

    def __init__(self, kb: KnowledgeBase) -> None:
        self._entities: dict[str, EntityRecord] = {}
        self._build(kb)

    def _add(
        self, name: str, kind: str, role: str, *, title: str, section: str, url: str
    ) -> None:
        key = name.strip().lower()
        if not key:
            return
        rec = self._entities.get(key)
        if rec is None:
            rec = EntityRecord(name=name.strip(), kind=kind)
            self._entities[key] = rec
        rec.roles.add(role)
        rec.related.append({"section": section, "title": title, "url": url})

    def _build(self, kb: KnowledgeBase) -> None:
        for v in kb.profile.ventures:
            self._add(
                v.name,
                "organization",
                f"venture ({v.role})",
                title=v.summary,
                section="ventures",
                url=v.url,
            )

        for p in kb.patents:
            self._add(
                p.company,
                "organization",
                "patent company",
                title=f"{p.jurisdiction} {p.number}: {p.title}",
                section="patents",
                url=p.url,
            )
            for person in _split_people(p.inventors):
                if person.lower() == "hastimal jangid":
                    continue
                self._add(
                    person,
                    "person",
                    "co-inventor",
                    title=f"{p.jurisdiction} {p.number}",
                    section="patents",
                    url=p.url,
                )

        for group_key in ("ieee", "journals", "bookChapters"):
            for item in kb.publications.get(group_key, []):
                authors = str(item.get("authors", ""))
                url = str(item.get("url") or "https://hastimal.com/research/")
                title = str(item.get("title", ""))
                for person in _split_people(authors):
                    if person.lower() == "hastimal jangid":
                        continue
                    self._add(
                        person,
                        "person",
                        "co-author",
                        title=title,
                        section=f"publications/{group_key}",
                        url=url,
                    )

        for group_key in ("upcoming", "completed2026"):
            for t in kb.talks.get(group_key, []):
                org = str(t.get("organizer", "")).strip()
                if org:
                    self._add(
                        org,
                        "organization",
                        "conference / meetup organizer",
                        title=str(t.get("title", "")),
                        section="talks",
                        url=str(t.get("url") or "https://hastimal.com/talks/"),
                    )

        for m in kb.credentials.memberships:
            org = str(m.get("org", "")).strip()
            if org:
                self._add(
                    org,
                    "organization",
                    f"membership ({m.get('grade', 'Member')})",
                    title=f"{m.get('org')} — {m.get('grade')}",
                    section="credentials",
                    url=str(m.get("url") or "https://hastimal.com/credentials/"),
                )

    def search(self, query: str, *, kind: str | None = None, limit: int = 10) -> list[dict[str, object]]:
        q = query.strip().lower()
        if not q:
            return []
        exact: list[EntityRecord] = []
        partial: list[EntityRecord] = []
        for key, rec in self._entities.items():
            if kind and rec.kind != kind:
                continue
            if key == q:
                exact.append(rec)
            elif q in key or any(token.startswith(q) for token in key.split()):
                partial.append(rec)
        matches = exact + sorted(partial, key=lambda r: (-len(r.related), r.name))
        return [m.to_dict() for m in matches[:limit]]
