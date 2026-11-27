from fastapi.testclient import TestClient

from web.app import app

client = TestClient(app)


def test_list_returns_both_tasks():
    tasks = client.get("/api/tasks").json()
    ids = {t["id"] for t in tasks}
    assert {"cobol-interest-fix", "sales-report-outcome"} <= ids
    assert all(t["difficulty"] in {"easy", "medium", "hard"} for t in tasks)


def test_detail_has_statement_and_difficulty():
    t = client.get("/api/tasks/cobol-interest-fix").json()
    assert "interest.cbl" in t["statement"]
    assert t["difficulty"] == "easy" and t["difficulty_note"]


def test_unknown_task_404():
    assert client.get("/api/tasks/nope").status_code == 404


def test_index_served():
    assert "<title>Sample tasks</title>" in client.get("/").text
