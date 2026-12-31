from pathlib import Path

from hastimal_agent.knowledge.entities import EntityIndex
from hastimal_agent.knowledge.loader import KnowledgeLoader
from hastimal_agent.knowledge.store import KnowledgeStore
from hastimal_agent.tools.portfolio import PortfolioTools

FIXTURE = Path(__file__).parent / "fixtures" / "knowledge.json"


def _index() -> EntityIndex:
    return EntityIndex(KnowledgeLoader.from_file(FIXTURE))


def test_partial_name_matches_co_inventors() -> None:
    idx = _index()
    jay = idx.search("Jay", kind="person")
    assert any("Jayantilal Prajapat" in str(m["name"]) for m in jay)

    harsh = idx.search("Harsh", kind="person")
    assert any("Harsh Jangid" in str(m["name"]) for m in harsh)

    arvind = idx.search("Arvind", kind="person")
    assert any("Arvind Kumar" in str(m["name"]) for m in arvind)


def test_coozmoo_organization_relationship() -> None:
    store = KnowledgeStore(fallback_path=FIXTURE)
    store.load_local(FIXTURE)
    tools = PortfolioTools(store)
    res = tools.search_entities("Coozmoo", kind="organization")
    assert res["count"] >= 1
    roles = res["items"][0]["roles"]
    assert any("patent" in r or "venture" in r for r in roles)
