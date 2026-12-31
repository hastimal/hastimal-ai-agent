from pathlib import Path

import pytest

from hastimal_agent.knowledge.loader import KnowledgeLoader, KnowledgeLoadError

FIXTURE = Path(__file__).parent / "fixtures" / "knowledge.json"


def test_load_fixture_validates_schema() -> None:
    kb = KnowledgeLoader.from_file(FIXTURE)
    assert kb.schemaVersion == "1.0.0"
    assert kb.site == "https://hastimal.com"
    assert kb.profile.name == "Hastimal Jangid"
    assert kb.stats.publishedIeeePapers == len(kb.publications["ieee"])
    assert kb.stats.patentsFiled == len(kb.patents)
    assert kb.stats.earnedCertifications == sum(
        g.count for g in kb.credentials.earnedByProvider
    )
    assert kb.stats.roadmapCertifications == len(kb.credentials.roadmap)


def test_earned_and_roadmap_certifications_are_separate() -> None:
    kb = KnowledgeLoader.from_file(FIXTURE)
    earned_names = {
        c["name"]
        for g in kb.credentials.earnedByProvider
        for c in g.certifications
    }
    roadmap_names = {r.name for r in kb.credentials.roadmap}
    assert earned_names.isdisjoint(roadmap_names)
    assert "Kubestronaut" in roadmap_names
    assert "Golden Kubestronaut" in roadmap_names


def test_patents_marked_not_granted() -> None:
    kb = KnowledgeLoader.from_file(FIXTURE)
    assert len(kb.patents) == 2
    assert all(p.isGranted is False for p in kb.patents)


def test_invalid_json_raises() -> None:
    with pytest.raises(KnowledgeLoadError):
        KnowledgeLoader.parse("{not-valid-json")


def test_banned_pattern_rejected() -> None:
    raw = FIXTURE.read_text(encoding="utf-8") + " mail.google.com"
    with pytest.raises(KnowledgeLoadError, match="Privacy check failed"):
        KnowledgeLoader.parse(raw)


def test_missing_file_raises() -> None:
    with pytest.raises(KnowledgeLoadError, match="not found"):
        KnowledgeLoader.from_file("/tmp/does-not-exist-knowledge.json")
