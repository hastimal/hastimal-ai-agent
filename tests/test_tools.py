from pathlib import Path

from hastimal_agent.knowledge.store import KnowledgeStore
from hastimal_agent.tools.portfolio import PortfolioTools

FIXTURE = Path(__file__).parent / "fixtures" / "knowledge.json"


def _make_tools() -> PortfolioTools:
    store = KnowledgeStore(source_url="https://invalid.local/knowledge.json", fallback_path=FIXTURE)
    store.load_local(FIXTURE)
    return PortfolioTools(store)


def test_profile_and_stats() -> None:
    tools = _make_tools()
    prof = tools.get_profile()
    assert prof["items"]["name"] == "Hastimal Jangid"
    assert prof["freshness"]["isStale"] is False

    stats = tools.get_portfolio_stats()["items"]
    assert stats["publishedIeeePapers"] == 16
    assert stats["publishedJournals"] == 3
    assert stats["publishedBookChapters"] == 3
    assert stats["acceptedForthcoming"] == 9
    assert stats["earnedCertifications"] == 58
    assert stats["roadmapCertifications"] == 2


def test_search_publications_distinguishes_status() -> None:
    tools = _make_tools()
    ieee = tools.search_publications(category="ieee", status="published")
    assert ieee["count"] == 16

    accepted = tools.search_publications(status="accepted_forthcoming")
    assert accepted["count"] == 9


def test_patents_and_books() -> None:
    tools = _make_tools()
    patents = tools.get_patents()
    assert patents["count"] == 2
    assert all(p["isGranted"] is False for p in patents["items"])

    forthcoming = tools.get_books(status="forthcoming")
    assert forthcoming["count"] == 2


def test_talks_and_media() -> None:
    tools = _make_tools()
    upcoming = tools.search_talks(upcoming_only=True)
    assert upcoming["count"] == 7

    media = tools.get_media_and_press(kind="appearances")
    assert media["count"] == 5


def test_open_source_contributions_merged_vs_open() -> None:
    tools = _make_tools()
    all_c = tools.get_open_source_contributions()
    merged = tools.get_open_source_contributions(merged_only=True)
    assert all_c["count"] == 5
    assert merged["count"] == 1
    assert "adk-python" in merged["items"][0]["org"].lower()


def test_credentials_keeps_roadmap_separate() -> None:
    tools = _make_tools()
    creds = tools.get_credentials(provider="AWS", include_roadmap=True)
    assert creds["items"]["earnedCount"] == 12
    assert len(creds["items"]["roadmap"]) == 2

    no_roadmap = tools.get_credentials(include_roadmap=False)
    assert "roadmap" not in no_roadmap["items"]


def test_community_expertise_and_global_search() -> None:
    tools = _make_tools()
    leadership = tools.get_community_and_judging(section="leadership")
    assert leadership["count"] == 3

    expertise = tools.get_expertise(area="Governance")
    assert expertise["count"] == 1

    hits = tools.search_portfolio("Docker")
    assert hits["count"] >= 2


def test_fallback_marks_stale_when_remote_unavailable() -> None:
    store = KnowledgeStore(
        source_url="http://127.0.0.1:9/nonexistent.json",
        fallback_path=FIXTURE,
        cache_ttl_seconds=0,
    )
    kb = store.get()
    assert kb.profile.name == "Hastimal Jangid"
    assert store.freshness()["isStale"] is True
