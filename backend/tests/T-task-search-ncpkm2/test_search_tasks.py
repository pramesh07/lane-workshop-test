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


def test_blank_query_returns_everything_and_no_match_returns_empty(
    clean_tasks, auth_headers
):
    _seed(("Alpha", None), ("Beta", "second"))

    unfiltered = client.get("/api/tasks", headers=auth_headers)
    assert unfiltered.status_code == 200
    assert len(unfiltered.json()) == 2

    for blank in ("", "   "):
        res = _search(auth_headers, blank)
        assert res.status_code == 200
        assert res.json() == unfiltered.json()

    none = _search(auth_headers, "zzz")
    assert none.status_code == 200
    assert none.json() == []


def test_wildcard_characters_match_literally_and_input_is_trimmed(
    clean_tasks, auth_headers
):
    _seed(
        ("100% done", None),
        ("snake_case name", None),
        ("abc", None),
        ("back\\slash", None),
        ("bug report", None),
    )

    def titles(q):
        res = _search(auth_headers, q)
        assert res.status_code == 200
        return [t["title"] for t in res.json()]

    assert titles("%") == ["100% done"]
    assert titles("a_c") == []
    assert titles("_") == ["snake_case name"]
    assert titles("\\") == ["back\\slash"]
    assert titles(" bug ") == ["bug report"]


def test_query_length_limit_and_sql_metacharacters(clean_tasks, auth_headers):
    _seed(("O'Brien; DROP TABLE tasks", None))

    assert _search(auth_headers, "a" * 201).status_code == 422
    assert _search(auth_headers, "a" * 200).status_code == 200

    res = _search(auth_headers, "O'Brien; DROP")
    assert res.status_code == 200
    assert [t["title"] for t in res.json()] == ["O'Brien; DROP TABLE tasks"]


def test_filtered_results_keep_order_and_shape(clean_tasks, auth_headers):
    db = SessionLocal()
    db.add_all(
        [
            Task(title="match b", status=TaskStatus.DONE, position=2),
            Task(title="match a", status=TaskStatus.TODO, position=2),
            Task(title="match c", status=TaskStatus.TODO, position=1),
            Task(title="other", status=TaskStatus.TODO, position=3),
        ]
    )
    db.commit()
    db.close()

    full = client.get("/api/tasks", headers=auth_headers).json()
    filtered = _search(auth_headers, "match").json()

    assert filtered == [t for t in full if t["title"].startswith("match")]
    assert set(filtered[0]) == set(full[0])



def test_matches_a_term_in_the_middle_of_a_word(clean_tasks, auth_headers):
    _seed(("Fix Login bug", None), ("Other", "nothing"))

    res = _search(auth_headers, "ogi")

    assert [t["title"] for t in res.json()] == ["Fix Login bug"]
