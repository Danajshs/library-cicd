"""API тестілері (FastAPI TestClient)."""
from fastapi.testclient import TestClient

from library.api import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"


def test_books_search():
    assert len(client.get("/books", params={"genre": "Роман"}).json()) == 2


def test_borrow_ok_and_error():
    assert client.post("/borrow", json={"book_id": 3, "member": "api_user"}).status_code == 201
    assert client.post("/borrow", json={"book_id": 99, "member": "api_user"}).status_code == 400
