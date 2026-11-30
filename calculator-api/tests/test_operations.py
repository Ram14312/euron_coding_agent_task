"""Tests for all arithmetic endpoints: add, subtract, multiply, divide, power."""

from fastapi.testclient import TestClient

from app.main import app


def test_add_basic() -> None:
    client = TestClient(app)
    resp = client.post("/add", json={"a": 10, "b": 5})
    assert resp.status_code == 200
    data = resp.json()
    assert data["operation"] == "add"
    assert data["a"] == 10
    assert data["b"] == 5
    assert data["result"] == 15


def test_add_negative_numbers() -> None:
    client = TestClient(app)
    resp = client.post("/add", json={"a": -3, "b": -7})
    assert resp.status_code == 200
    assert resp.json()["result"] == -10


def test_add_decimals() -> None:
    client = TestClient(app)
    resp = client.post("/add", json={"a": 1.5, "b": 2.3})
    assert resp.status_code == 200
    assert abs(resp.json()["result"] - 3.8) < 1e-9


def test_subtract_basic() -> None:
    client = TestClient(app)
    resp = client.post("/subtract", json={"a": 10, "b": 5})
    assert resp.status_code == 200
    data = resp.json()
    assert data["operation"] == "subtract"
    assert data["result"] == 5


def test_subtract_negative_result() -> None:
    client = TestClient(app)
    resp = client.post("/subtract", json={"a": 3, "b": 8})
    assert resp.status_code == 200
    assert resp.json()["result"] == -5


def test_multiply_basic() -> None:
    client = TestClient(app)
    resp = client.post("/multiply", json={"a": 4, "b": 5})
    assert resp.status_code == 200
    data = resp.json()
    assert data["operation"] == "multiply"
    assert data["result"] == 20


def test_multiply_by_zero() -> None:
    client = TestClient(app)
    resp = client.post("/multiply", json={"a": 100, "b": 0})
    assert resp.status_code == 200
    assert resp.json()["result"] == 0


def test_multiply_decimals() -> None:
    client = TestClient(app)
    resp = client.post("/multiply", json={"a": 2.5, "b": 4.0})
    assert resp.status_code == 200
    assert abs(resp.json()["result"] - 10.0) < 1e-9


def test_divide_basic() -> None:
    client = TestClient(app)
    resp = client.post("/divide", json={"a": 10, "b": 2})
    assert resp.status_code == 200
    data = resp.json()
    assert data["operation"] == "divide"
    assert data["result"] == 5.0


def test_divide_by_zero() -> None:
    client = TestClient(app)
    resp = client.post("/divide", json={"a": 10, "b": 0})
    assert resp.status_code == 400
    assert "division by zero" in resp.json()["detail"].lower()


def test_divide_negative() -> None:
    client = TestClient(app)
    resp = client.post("/divide", json={"a": -10, "b": 2})
    assert resp.status_code == 200
    assert resp.json()["result"] == -5.0


def test_divide_decimal_result() -> None:
    client = TestClient(app)
    resp = client.post("/divide", json={"a": 7, "b": 2})
    assert resp.status_code == 200
    assert abs(resp.json()["result"] - 3.5) < 1e-9


def test_power_basic() -> None:
    client = TestClient(app)
    resp = client.post("/power", json={"a": 2, "b": 3})
    assert resp.status_code == 200
    data = resp.json()
    assert data["operation"] == "power"
    assert data["result"] == 8


def test_power_zero_exponent() -> None:
    client = TestClient(app)
    resp = client.post("/power", json={"a": 5, "b": 0})
    assert resp.status_code == 200
    assert resp.json()["result"] == 1


def test_power_negative_exponent() -> None:
    client = TestClient(app)
    resp = client.post("/power", json={"a": 2, "b": -1})
    assert resp.status_code == 200
    assert abs(resp.json()["result"] - 0.5) < 1e-9


def test_power_large_result() -> None:
    """Negative base with fractional exponent produces NaN."""
    client = TestClient(app)
    resp = client.post("/power", json={"a": -2, "b": 0.5})
    assert resp.status_code == 400


def test_add_missing_fields() -> None:
    client = TestClient(app)
    resp = client.post("/add", json={"a": 10})
    assert resp.status_code == 422


def test_add_string_input() -> None:
    client = TestClient(app)
    resp = client.post("/add", json={"a": "hello", "b": 5})
    assert resp.status_code == 422


def test_add_boolean_input() -> None:
    client = TestClient(app)
    resp = client.post("/add", json={"a": True, "b": 5})
    assert resp.status_code == 422


def test_add_null_input() -> None:
    client = TestClient(app)
    resp = client.post("/add", json={"a": None, "b": 5})
    assert resp.status_code == 422


def test_add_nan_input() -> None:
    client = TestClient(app)
    resp = client.post("/add", json={"a": "NaN", "b": 5})
    assert resp.status_code == 422


def test_add_infinity_input() -> None:
    client = TestClient(app)
    resp = client.post("/add", json={"a": "Infinity", "b": 5})
    assert resp.status_code == 422


def test_invalid_json_body() -> None:
    client = TestClient(app)
    resp = client.post("/add", content="not json", headers={"Content-Type": "application/json"})
    assert resp.status_code == 422
