from __future__ import annotations

from fastapi.testclient import TestClient

from jobs.evaluation.__main__ import main as eval_main
from jobs.finetune.__main__ import main as finetune_main
from jobs.ingestion.__main__ import main as ingest_main
from services.agentops.src.main import app as agentops_app
from services.analyst.src.main import app as analyst_app
from services.critic.src.main import app as critic_app
from services.kb.src.main import app as kb_app
from services.scorer.src.main import app as scorer_app
from services.scouts.src.main import app as scouts_app
from services.tools.src.main import app as tools_app
from services.validators.src.main import app as validators_app

MEMBER2_APPS = [
    ("scouts", scouts_app),
    ("tools", tools_app),
    ("kb", kb_app),
    ("analyst", analyst_app),
    ("validators", validators_app),
    ("scorer", scorer_app),
    ("critic", critic_app),
    ("agentops", agentops_app),
]


def test_all_member2_services_health_and_fixture_ready(monkeypatch) -> None:
    monkeypatch.setenv("FIXTURE_MODE", "true")
    for name, app in MEMBER2_APPS:
        client = TestClient(app)
        health = client.get("/health")
        assert health.status_code == 200
        assert health.json() == {"service": name, "alive": True}

        ready = client.get("/ready")
        assert ready.status_code == 200
        assert ready.json()["ready"] is True


def test_kb_and_scorer_unready_without_dependencies(monkeypatch) -> None:
    monkeypatch.delenv("FIXTURE_MODE", raising=False)
    monkeypatch.delenv("KB_DATABASE_URL", raising=False)
    monkeypatch.delenv("KB_SNAPSHOT_VERSION", raising=False)
    kb_ready = TestClient(kb_app).get("/ready")
    assert kb_ready.status_code == 503
    assert kb_ready.json()["ready"] is False

    monkeypatch.setenv("SCORER_MODEL_PATH", "/nonexistent/scorer.gguf")
    scorer_ready = TestClient(scorer_app).get("/ready")
    assert scorer_ready.status_code == 503
    assert scorer_ready.json()["ready"] is False


def test_member2_stub_endpoints_and_schema_validation(monkeypatch) -> None:
    monkeypatch.setenv("FIXTURE_MODE", "true")
    scouts_client = TestClient(scouts_app)
    assert scouts_client.post("/scout", json={"sources": ["github"], "query": "cli"}).status_code == 200
    assert scouts_client.post("/scout", json={"sources": [], "query": "cli"}).status_code == 422

    tools_client = TestClient(tools_app)
    assert (
        tools_client.post(
            "/fetch",
            json={"source": "hackernews", "url": "https://hacker-news.firebaseio.com/v0/item/1.json"},
        ).status_code
        == 200
    )
    assert tools_client.post("/fetch", json={"source": "hackernews", "url": "not-a-url"}).status_code == 422

    kb_client = TestClient(kb_app)
    assert kb_client.post("/search", json={"query": "floor plan", "top_k": 5}).status_code == 200
    assert kb_client.get("/cards/hn_1").status_code == 404

    scorer_client = TestClient(scorer_app)
    res = scorer_client.post(
        "/score",
        json={"dimension": "demand_pain", "idea_text": "CLI tool", "rubric_version": "v1"},
    )
    assert res.status_code == 200
    assert res.json()["status"] == "ABSTAINED"


def test_member2_job_entrypoints() -> None:
    assert ingest_main(["--dry-run", "--target", "10", "--sources", "github"]) == 0
    assert ingest_main(["--target", "10"]) == 2
    assert finetune_main(["status"]) == 0
    assert finetune_main(["train"]) == 2
    assert eval_main(["--suite", "retrieval", "--dry-run"]) == 0
    assert eval_main(["--suite", "retrieval"]) == 2
