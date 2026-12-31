from contextlib import closing
import json
import sqlite3
import pytest
from app import create_app, export_tasks, load_exported_tasks


@pytest.fixture
def app_env(tmp_path):
    db_path = tmp_path / "tasks.db"
    json_path = tmp_path / "tasks.json"
    app = create_app(db_path, json_path)
    return app, app.test_client(), db_path, json_path


def test_create_task(app_env):
    _, client, db_path, json_path = app_env
    response = client.post("/tasks", json={"title": "Вивчити pytest"})
    assert response.status_code == 201
    assert response.get_json() == {"id": 1, "title": "Вивчити pytest"}

    with closing(sqlite3.connect(db_path)) as conn:
        rows = conn.execute("SELECT id, title FROM tasks").fetchall()
    assert rows == [(1, "Вивчити pytest")]

    saved = json.loads(json_path.read_text(encoding="utf-8"))
    assert saved == [{"id": 1, "title": "Вивчити pytest"}]


def test_list_tasks(app_env):
    _, client, _, _ = app_env
    res_empty = client.get("/tasks")
    assert res_empty.status_code == 200
    assert res_empty.get_json() == []

    client.post("/tasks", json={"title": "Нове завдання"})
    res = client.get("/tasks")
    assert res.status_code == 200
    assert res.get_json() == [{"id": 1, "title": "Нове завдання"}]


def test_tasks_order_in_db(app_env):
    _, client, db_path, _ = app_env
    client.post("/tasks", json={"title": "Перше"})
    client.post("/tasks", json={"title": "Друге"})

    with closing(sqlite3.connect(db_path)) as conn:
        rows = conn.execute("SELECT title FROM tasks ORDER BY id ASC").fetchall()
    assert [r[0] for r in rows] == ["Перше", "Друге"]


def test_create_task_without_title(app_env):
    _, client, _, _ = app_env
    assert client.post("/tasks", json={}).status_code == 400


@pytest.mark.parametrize("bad_title", [None, 123, "", "   ", ["масив"]])
def test_create_task_rejects_invalid_title(app_env, bad_title):
    _, client, _, _ = app_env
    assert client.post("/tasks", json={"title": bad_title}).status_code == 400


def test_export_empty_list(app_env):
    _, _, db_path, json_path = app_env
    export_tasks(db_path, json_path)
    assert json.loads(json_path.read_text(encoding="utf-8")) == []


def test_corrupted_json_file(tmp_path):
    json_path = tmp_path / "tasks.json"
    json_path.write_text("{broken json", encoding="utf-8")
    assert load_exported_tasks(json_path) == []


def test_delete_task(app_env):
    _, client, db_path, json_path = app_env
    first_id = client.post("/tasks", json={"title": "Видалити мене"}).get_json()["id"]
    second_id = client.post("/tasks", json={"title": "Залишити"}).get_json()["id"]

    assert client.delete(f"/tasks/{first_id}").status_code == 200

    with closing(sqlite3.connect(db_path)) as conn:
        rows = conn.execute("SELECT id, title FROM tasks ORDER BY id ASC").fetchall()
    assert rows == [(second_id, "Залишити")]

    saved = json.loads(json_path.read_text(encoding="utf-8"))
    assert saved == [{"id": second_id, "title": "Залишити"}]
    assert client.delete("/tasks/999").status_code == 404