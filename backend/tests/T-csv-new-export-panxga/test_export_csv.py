import csv
import io

import pytest
from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import Task, TaskStatus

client = TestClient(app)

CSV_COLUMNS = ["id", "title", "description", "status", "position", "created_at", "updated_at"]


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


def test_export_csv_all_statuses(clean_tasks, auth_headers):
    db = SessionLocal()
    tasks = [
        Task(title="Todo task", description=None, status=TaskStatus.TODO, position=1),
        Task(title="In progress task", description="wip", status=TaskStatus.IN_PROGRESS, position=1),
        Task(title="In review task", description="in review", status=TaskStatus.IN_REVIEW, position=1),
        Task(title="Done task", description="all done", status=TaskStatus.DONE, position=1),
    ]
    db.add_all(tasks)
    db.commit()
    for task in tasks:
        db.refresh(task)
    task_ids = {str(task.id) for task in tasks}
    db.close()

    json_resp = client.get("/api/tasks", headers=auth_headers)
    assert json_resp.status_code == 200
    json_by_id = {row["id"]: row for row in json_resp.json()}

    export_resp = client.get("/api/tasks/export", headers=auth_headers)
    assert export_resp.status_code == 200
    assert "csv" in export_resp.headers["content-type"].lower()

    reader = csv.reader(io.StringIO(export_resp.text))
    rows = list(reader)
    header, *data_rows = rows
    assert header == CSV_COLUMNS

    seen_ids = set()
    for row_id, title, description, status, position, created_at, updated_at in data_rows:
        if row_id not in task_ids:
            continue
        seen_ids.add(row_id)
        expected = json_by_id[row_id]
        assert title == expected["title"]
        assert description == (expected["description"] or "")
        assert status == expected["status"]
        assert float(position) == expected["position"]
        assert created_at == expected["created_at"]
        assert updated_at == expected["updated_at"]

    assert seen_ids == task_ids

    db = SessionLocal()
    remaining = db.query(Task).count()
    db.close()
    assert remaining == len(tasks)


def test_export_csv_zero_tasks(clean_tasks, auth_headers):
    export_resp = client.get("/api/tasks/export", headers=auth_headers)
    assert export_resp.status_code == 200

    reader = csv.reader(io.StringIO(export_resp.text))
    rows = list(reader)
    assert rows == [CSV_COLUMNS]
