from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_search_requires_authentication():
    assert client.get("/api/tasks", params={"q": "x"}).status_code == 401
