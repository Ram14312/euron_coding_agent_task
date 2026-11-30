"""Tests for the /history endpoint."""

from fastapi.testclient import TestClient

from app.main import _history, app


def _clear_history() -> None:
    _history.clear()


def test_history_empty() -> None:
    _clear_history()
    client = TestClient(app)
    resp = client.get("/history")
    assert resp.status_code == 200
    data = resp.json()
    assert data["count"] == 0
    assert data["history"] == []


def test_history_records_addition() -> None:
    _clear_history()
    client = TestClient(app)
    client.post("/add", json={"a": 10, "b": 5})
    resp = client.get("/history")
    assert resp.status_code == 200
    data = resp.json()
    assert data["count"] == 1
    entry = data["history"][0]
    assert entry["operation"] == "add"
    assert entry["a"] == 10
    assert entry["b"] == 5
    assert entry["result"] == 15
    assert "timestamp" in entry


def test_history_newest_first() -> None:
    _clear_history()
    client = TestClient(app)
    client.post("/add", json={"a": 1, "b": 1})
    client.post("/subtract", json={"a": 10, "b": 3})
    resp = client.get("/history")
    data = resp.json()
    assert data["count"] == 2
    assert data["history"][0]["operation"] == "subtract"
    assert data["history"][1]["operation"] == "add"


def test_history_max_20_entries() -> None:
    _clear_history()
    client = TestClient(app)
    for i in range(25):
        client.post("/add", json={"a": i, "b": i})
    resp = client.get("/history")
    data = resp.json()
    assert data["count"] == 20
    # The most recent entry should be the last one added (i=24)
    assert data["history"][0]["a"] == 24
    assert data["history"][0]["b"] == 24


def test_history_excludes_failed_division() -> None:
    _clear_history()
    client = TestClient(app)
    client.post("/add", json={"a": 1, "b": 1})
    client.post("/divide", json={"a": 10, "b": 0})  # fails
    resp = client.get("/history")
    data = resp.json()
    assert data["count"] == 1
    assert data["history"][0]["operation"] == "add"


def test_history_excludes_failed_expression() -> None:
    _clear_history()
    client = TestClient(app)
    client.post("/add", json={"a": 2, "b": 2})
    client.post("/calculate", json={"expression": "__import__('os'})"})  # fails
    resp = client.get("/history")
    data = resp.json()
    assert data["count"] == 1
    assert data["history"][0]["operation"] == "add"


def test_history_includes_calculate() -> None:
    _clear_history()
    client = TestClient(app)
    client.post("/calculate", json={"expression": "2 + 3"})
    resp = client.get("/history")
    data = resp.json()
    assert data["count"] == 1
    entry = data["history"][0]
    assert entry["operation"] == "calculate"
    assert entry["result"] == 5
    assert "expression" in entry


def test_history_records_all_operations() -> None:
    _clear_history()
    client = TestClient(app)
    client.post("/add", json={"a": 1, "b": 2})
    client.post("/subtract", json={"a": 10, "b": 3})
    client.post("/multiply", json={"a": 3, "b": 4})
    client.post("/divide", json={"a": 8, "b": 2})
    client.post("/power", json={"a": 2, "b": 3})
    resp = client.get("/history")
    data = resp.json()
    assert data["count"] == 5
    operations = [e["operation"] for e in data["history"]]
    assert operations == ["power", "divide", "multiply", "subtract", "add"]
