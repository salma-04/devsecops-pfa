import pytest

from app.main import create_app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path}/t.db")
    return create_app().test_client()


def test_health(client):
    assert client.get("/health").json == {"status": "ok"}


def test_search(client):
    assert client.get("/api/products?q=sou").json == [{"name": "Souris", "price": 120}]


def test_sql_injection_returns_nothing(client):
    assert client.get("/api/products", query_string={"q": "' OR '1'='1"}).json == []


def test_xss_is_escaped(client):
    body = client.get("/", query_string={"q": "<script>alert(1)</script>"}).get_data(as_text=True)
    assert "<script>" not in body


def test_security_headers(client):
    headers = client.get("/").headers
    assert headers["X-Content-Type-Options"] == "nosniff"
    assert "default-src 'self'" in headers["Content-Security-Policy"]
