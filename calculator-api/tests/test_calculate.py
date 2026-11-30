"""Tests for the /calculate expression evaluation endpoint."""

from fastapi.testclient import TestClient

from app.main import app


def test_calculate_simple_addition() -> None:
    client = TestClient(app)
    resp = client.post("/calculate", json={"expression": "2 + 3"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["expression"] == "2 + 3"
    assert data["result"] == 5


def test_calculate_operator_precedence() -> None:
    """2 + 3 * 4 = 14 (multiplication before addition)."""
    client = TestClient(app)
    resp = client.post("/calculate", json={"expression": "2 + 3 * 4"})
    assert resp.status_code == 200
    assert resp.json()["result"] == 14


def test_calculate_parentheses() -> None:
    """(2 + 3) * 4 = 20."""
    client = TestClient(app)
    resp = client.post("/calculate", json={"expression": "(2 + 3) * 4"})
    assert resp.status_code == 200
    assert resp.json()["result"] == 20


def test_calculate_division() -> None:
    client = TestClient(app)
    resp = client.post("/calculate", json={"expression": "10 / 2"})
    assert resp.status_code == 200
    assert resp.json()["result"] == 5


def test_calculate_division_by_zero() -> None:
    client = TestClient(app)
    resp = client.post("/calculate", json={"expression": "10 / 0"})
    assert resp.status_code == 400
    assert "division by zero" in resp.json()["detail"].lower()


def test_calculate_exponentiation() -> None:
    client = TestClient(app)
    resp = client.post("/calculate", json={"expression": "2 ** 3"})
    assert resp.status_code == 200
    assert resp.json()["result"] == 8


def test_calculate_unary_negative() -> None:
    client = TestClient(app)
    resp = client.post("/calculate", json={"expression": "-5 + 3"})
    assert resp.status_code == 200
    assert resp.json()["result"] == -2


def test_calculate_unary_positive() -> None:
    client = TestClient(app)
    resp = client.post("/calculate", json={"expression": "+5"})
    assert resp.status_code == 200
    assert resp.json()["result"] == 5


def test_calculate_nested_parentheses() -> None:
    client = TestClient(app)
    resp = client.post("/calculate", json={"expression": "((2 + 3)) * 4"})
    assert resp.status_code == 200
    assert resp.json()["result"] == 20


def test_calculate_complex_expression() -> None:
    """(2 + 3) * (4 - 1) / 3 = 5."""
    client = TestClient(app)
    resp = client.post("/calculate", json={"expression": "(2 + 3) * (4 - 1) / 3"})
    assert resp.status_code == 200
    assert abs(resp.json()["result"] - 5.0) < 1e-9


def test_calculate_float_expression() -> None:
    client = TestClient(app)
    resp = client.post("/calculate", json={"expression": "1.5 + 2.5"})
    assert resp.status_code == 200
    assert resp.json()["result"] == 4.0


def test_calculate_malicious_import() -> None:
    client = TestClient(app)
    resp = client.post(
        "/calculate",
        json={"expression": "__import__('os').system('ls')"},
    )
    assert resp.status_code == 400


def test_calculate_malicious_builtins() -> None:
    client = TestClient(app)
    resp = client.post(
        "/calculate",
        json={"expression": "().__class__.__bases__[0].__subclasses__()"},
    )
    assert resp.status_code == 400


def test_calculate_malicious_attribute_access() -> None:
    client = TestClient(app)
    resp = client.post(
        "/calculate",
        json={"expression": "__builtins__"},
    )
    assert resp.status_code == 400


def test_calculate_function_call_rejected() -> None:
    client = TestClient(app)
    resp = client.post(
        "/calculate",
        json={"expression": "open('etc/passwd')"},
    )
    assert resp.status_code == 400


def test_calculate_variable_rejected() -> None:
    client = TestClient(app)
    resp = client.post("/calculate", json={"expression": "x + 1"})
    assert resp.status_code == 400


def test_calculate_empty_expression() -> None:
    client = TestClient(app)
    resp = client.post("/calculate", json={"expression": ""})
    assert resp.status_code == 422


def test_calculate_whitespace_only() -> None:
    client = TestClient(app)
    resp = client.post("/calculate", json={"expression": "   "})
    assert resp.status_code == 422


def test_calculate_list_comprehension_rejected() -> None:
    client = TestClient(app)
    resp = client.post(
        "/calculate",
        json={"expression": "[1, 2, 3]"},
    )
    assert resp.status_code == 400


def test_calculate_too_long_expression() -> None:
    client = TestClient(app)
    long_expr = "1 + " * 300
    resp = client.post("/calculate", json={"expression": long_expr})
    assert resp.status_code == 400


def test_calculate_missing_field() -> None:
    client = TestClient(app)
    resp = client.post("/calculate", json={})
    assert resp.status_code == 422


def test_calculate_string_type_rejected() -> None:
    """Expression field must be a string, not a number."""
    client = TestClient(app)
    resp = client.post("/calculate", json={"expression": 123})
    assert resp.status_code == 422
