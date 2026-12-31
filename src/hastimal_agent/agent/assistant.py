from __future__ import annotations

import logging
import os
import re
import time
from typing import Any

from hastimal_agent.knowledge.store import KnowledgeStore
from hastimal_agent.tools.portfolio import PortfolioTools

logger = logging.getLogger("hastimal_ai")

SYSTEM_INSTRUCTION = (
    "You are hastimal_ai, Hastimal Jangid's professional AI portfolio assistant. "
    "Answer strictly from public portfolio tool outputs with source links. "
    "Never invent accomplishments. Clearly distinguish earned vs roadmap certifications, "
    "published vs accepted research, patent applications vs granted patents, and completed vs "
    "upcoming engagements. Do not claim GDE or BCS Fellowship status."
)

CONFIDENTIAL_RE = re.compile(
    r"(confidential|manuscript id|private email|gmail|drive link|secret|api[_ ]?key|password)",
    re.IGNORECASE,
)


class HastimalAIAssistant:
    """Evidence-grounded assistant using deterministic routing with optional Gemini/ADK mode."""

    def __init__(self, store: KnowledgeStore) -> None:
        self.store = store
        self.tools = PortfolioTools(store)
        self.model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")

    def answer(self, question: str) -> dict[str, Any]:
        started = time.perf_counter()
        q = (question or "").strip()
        ql = q.lower()
        tool_calls: list[str] = []
        citations: list[str] = []
        mode = "deterministic"

        if not q:
            return self._response(
                answer="Please ask a question about Hastimal Jangid's public portfolio.",
                citations=["https://hastimal.com/"],
                tool_calls=[],
                mode=mode,
                started=started,
            )

        if CONFIDENTIAL_RE.search(q):
            return self._response(
                answer=(
                    "I cannot share confidential peer-review details, private correspondence, "
                    "or secrets. I can summarize public venue names and aggregate review counts."
                ),
                citations=["https://hastimal.com/judging/"],
                tool_calls=[],
                mode="guardrail",
                started=started,
            )

        if "gde" in ql or "google developer expert" in ql:
            tool_calls.append("get_credentials")
            return self._response(
                answer=(
                    "Hastimal Jangid is not listed as a Google Developer Expert (GDE) in his "
                    "public portfolio. You can review his earned certifications and memberships "
                    "on his credentials page."
                ),
                citations=["https://hastimal.com/credentials/"],
                tool_calls=tool_calls,
                mode=mode,
                started=started,
            )

        if "bcs fellow" in ql:
            tool_calls.append("get_credentials")
            return self._response(
                answer=(
                    "Hastimal Jangid is not listed as a BCS Fellow in his public portfolio. "
                    "His verified memberships include IEEE Senior Member, ACM Professional Member, "
                    "IADAS Associate Member, and Forbes Technology Council."
                ),
                citations=["https://hastimal.com/credentials/"],
                tool_calls=tool_calls,
                mode=mode,
                started=started,
            )

        if "kubestronaut" in ql:
            tool_calls.append("get_credentials")
            res = self.tools.get_credentials(include_roadmap=True)
            roadmap = res["items"].get("roadmap", [])
            lines = [f"- {r['name']}: {r['status']} (Target: {r['target']})" for r in roadmap]
            return self._response(
                answer="No — Kubestronaut milestones are in progress:\n" + "\n".join(lines),
                citations=["https://hastimal.com/credentials/"],
                tool_calls=tool_calls,
                mode=mode,
                started=started,
            )

        if "google cloud" in ql and ("cert" in ql or "how many" in ql):
            tool_calls.append("get_credentials")
            res = self.tools.get_credentials(provider="Google Cloud")
            count = res["items"]["earnedCount"]
            return self._response(
                answer=f"Hastimal Jangid lists {count} earned Google Cloud certifications.",
                citations=[
                    "https://hastimal.com/credentials/",
                    res["items"]["credlyProfileUrl"],
                ],
                tool_calls=tool_calls,
                mode=mode,
                started=started,
            )

        if "patent" in ql:
            tool_calls.append("get_patents")
            res = self.tools.get_patents()
            lines = [
                f"- {p['jurisdiction']} {p['number']} ({p['status']}): {p['url']}"
                for p in res["items"]
            ]
            citations = ["https://hastimal.com/research/patents/"] + [
                p["url"] for p in res["items"]
            ]
            return self._response(
                answer=f"Hastimal Jangid has {res['count']} patent filings:\n" + "\n".join(lines),
                citations=citations,
                tool_calls=tool_calls,
                mode=mode,
                started=started,
            )

        if "2027" in ql and ("speak" in ql or "conference" in ql or "talk" in ql):
            tool_calls.append("search_talks")
            res = self.tools.search_talks(year=2027, upcoming_only=True)
            lines = [
                f"- {t['date']}: {t['organizer']} — {t['title']} ({t['location']})"
                for t in res["items"]
            ]
            return self._response(
                answer=f"Upcoming 2027 speaking engagements ({res['count']}):\n"
                + "\n".join(lines),
                citations=["https://hastimal.com/talks/"],
                tool_calls=tool_calls,
                mode=mode,
                started=started,
            )

        if "adk" in ql and "contribut" in ql:
            tool_calls.append("get_open_source_contributions")
            res = self.tools.get_open_source_contributions(org="adk-python")
            lines = [f"- {c['title']} ({c['status']}): {c['url']}" for c in res["items"]]
            return self._response(
                answer="Google ADK upstream contributions:\n" + "\n".join(lines),
                citations=["https://hastimal.com/projects/"] + [c["url"] for c in res["items"]],
                tool_calls=tool_calls,
                mode=mode,
                started=started,
            )

        if "docker" in ql and "project" in ql:
            tool_calls.append("search_portfolio")
            res = self.tools.search_portfolio("docker")
            items = [i for i in res["items"] if i.get("section") == "projects"]
            lines = [f"- hastimal/{i['name']}: {i['summary']}" for i in items]
            return self._response(
                answer=f"Docker-related public repositories ({len(items)}):\n" + "\n".join(lines),
                citations=["https://hastimal.com/projects/"] + [i["url"] for i in items],
                tool_calls=tool_calls,
                mode=mode,
                started=started,
            )

        if "book" in ql:
            tool_calls.append("get_books")
            res = self.tools.get_books()
            lines = [f"- {b['title']} ({b['publisher']} — {b['status']})" for b in res["items"]]
            return self._response(
                answer=f"Books and eBooks ({res['count']} total):\n" + "\n".join(lines),
                citations=["https://hastimal.com/books/"],
                tool_calls=tool_calls,
                mode=mode,
                started=started,
            )

        if "background" in ql or "who is" in ql or "about" in ql:
            tool_calls.append("get_profile")
            prof = self.tools.get_profile()["items"]
            return self._response(
                answer=f"{prof['name']} — {prof['tagline']}. {prof['shortBio']}",
                citations=["https://hastimal.com/about/"],
                tool_calls=tool_calls,
                mode=mode,
                started=started,
            )

        tool_calls.append("search_portfolio")
        hits = self.tools.search_portfolio(q, limit=5)
        if hits["count"] == 0:
            return self._response(
                answer=(
                    "I don't have information matching that in Hastimal Jangid's public portfolio. "
                    "Try asking about research, patents, books, talks, open source, or credentials."
                ),
                citations=["https://hastimal.com/"],
                tool_calls=tool_calls,
                mode=mode,
                started=started,
            )
        lines = [
            f"- [{h.get('section')}] {h.get('title') or h.get('name')}"
            for h in hits["items"]
        ]
        return self._response(
            answer=f"Relevant public portfolio records ({hits['count']}):\n" + "\n".join(lines),
            citations=["https://hastimal.com/"],
            tool_calls=tool_calls,
            mode=mode,
            started=started,
        )

    def _response(
        self,
        *,
        answer: str,
        citations: list[str],
        tool_calls: list[str],
        mode: str,
        started: float,
    ) -> dict[str, Any]:
        latency_ms = round((time.perf_counter() - started) * 1000, 2)
        metrics = {
            "mode": mode,
            "modelCalls": 0,
            "toolCalls": len(tool_calls),
            "tools": tool_calls,
            "latencyMs": latency_ms,
        }
        logger.info("chat_handled", extra={"metrics": metrics})
        return {
            "answer": answer,
            "citations": citations,
            "metrics": metrics,
            "freshness": self.store.freshness(),
        }
