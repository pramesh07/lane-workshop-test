import pytest
from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import Task, TaskStatus

client = TestClient(app)


@pytest.fixture
def clean_tasks():
    db = SessionLocal()
    db.query(Task).delete()
    db.commit()
    db.close()
    yield
    db = SessionLocal()
    db.query(Task).delete()
    db.commit()
    db.close()


def _seed(*rows):
    db = SessionLocal()
    db.add_all(
        [
            Task(
                title=title,
                description=description,
                status=TaskStatus.TODO,
                position=index + 1,
            )
            for index, (title, description) in enumerate(rows)
        ]
    )
    db.commit()
    db.close()


def _search(headers, q):
    return client.get("/api/tasks", params={"q": q}, headers=headers)


def test_matches_title_or_description_case_insensitively(clean_tasks, auth_headers):
    _seed(
        ("Fix Login bug", None),
        ("Write docs", "mentions the LOGIN page"),
        ("Unrelated", "nothing"),
    )

    res = _search(auth_headers, "login")

    assert res.status_code == 200
    assert sorted(t["title"] for t in res.json()) == ["Fix Login bug", "Write docs"]
