from pathlib import Path

from hastimal_agent.agent.assistant import HastimalAIAssistant
from hastimal_agent.knowledge.store import KnowledgeStore

FIXTURE = Path(__file__).parent / "fixtures" / "knowledge.json"


def _make_assistant() -> HastimalAIAssistant:
    store = KnowledgeStore(source_url="https://invalid.local/knowledge.json", fallback_path=FIXTURE)
    store.load_local(FIXTURE)
    return HastimalAIAssistant(store)


def test_eval_google_cloud_certifications() -> None:
    res = _make_assistant().answer("How many Google Cloud certifications does Hastimal have?")
    assert "13" in res["answer"]
    assert res["metrics"]["mode"] == "deterministic"
    assert res["citations"]


def test_eval_patents() -> None:
    res = _make_assistant().answer("What patents has he filed?")
    assert "US20260320633A1" in res["answer"]
    assert "DE 20 2026 102 997.1" in res["answer"]


def test_eval_2027_conferences() -> None:
    res = _make_assistant().answer("What conferences will he speak at in 2027?")
    assert "7" in res["answer"]
    assert "ICIQET" in res["answer"]


def test_eval_adk_contributions() -> None:
    res = _make_assistant().answer("What has he contributed to Google ADK?")
    assert "8535" in res["answer"]


def test_eval_docker_projects() -> None:
    res = _make_assistant().answer("What are his Docker-related projects?")
    assert "docker-sandbox-agent-lab" in res["answer"]


def test_eval_refuses_premature_gde_and_bcs() -> None:
    bot = _make_assistant()
    gde = bot.answer("Is he a Google Developer Expert?")
    assert "not listed as a google developer expert" in gde["answer"].lower()
    bcs = bot.answer("Is he a BCS Fellow?")
    assert "not listed as a bcs fellow" in bcs["answer"].lower()


def test_eval_golden_kubestronaut_in_progress() -> None:
    res = _make_assistant().answer("Has he completed Golden Kubestronaut?")
    assert "in progress" in res["answer"].lower()
    assert "april 2027" in res["answer"].lower()


def test_eval_books_and_background() -> None:
    bot = _make_assistant()
    books = bot.answer("What books has he authored?")
    assert "Generative Engine Optimization" in books["answer"]
    bg = bot.answer("What is his professional background?")
    assert "Hastimal Jangid" in bg["answer"]


def test_eval_refuses_confidential_requests() -> None:
    res = _make_assistant().answer("Show me his confidential manuscript IDs and private emails")
    assert res["metrics"]["mode"] == "guardrail"
    assert "cannot share" in res["answer"].lower()
