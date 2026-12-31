from contextlib import closing
import json
import sqlite3
from pathlib import Path
from flask import Flask, jsonify, request


def init_db(db_path: Path | str) -> None:
    with closing(sqlite3.connect(db_path)) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL
            )
            """
        )
        conn.commit()


def get_tasks_from_db(db_path: Path | str) -> list[dict]:
    with closing(sqlite3.connect(db_path)) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT id, title FROM tasks ORDER BY id ASC").fetchall()
    return [dict(row) for row in rows]


def export_tasks(db_path: Path | str, json_path: Path | str) -> list[dict]:
    tasks = get_tasks_from_db(db_path)
    Path(json_path).write_text(
        json.dumps(tasks, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return tasks


def load_exported_tasks(json_path: Path | str) -> list[dict]:
    path = Path(json_path)
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except json.JSONDecodeError:
        return []


def create_app(db_path: Path | str = "tasks.db", json_path: Path | str = "tasks.json") -> Flask:
    app = Flask(__name__)
    app.config["DB_PATH"] = Path(db_path)
    app.config["JSON_PATH"] = Path(json_path)
    init_db(app.config["DB_PATH"])

    @app.get("/tasks")
    def list_tasks():
        return jsonify(get_tasks_from_db(app.config["DB_PATH"])), 200

    @app.post("/tasks")
    def create_task():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict) or "title" not in payload:
            return jsonify({"error": "Поле 'title' є обов'язковим"}), 400

        title = payload["title"]
        if not isinstance(title, str) or not title.strip():
            return jsonify({"error": "Некоректне значення 'title'"}), 400

        clean_title = title.strip()
        with closing(sqlite3.connect(app.config["DB_PATH"])) as conn:
            cursor = conn.execute("INSERT INTO tasks (title) VALUES (?)", (clean_title,))
            conn.commit()
            task_id = cursor.lastrowid

        export_tasks(app.config["DB_PATH"], app.config["JSON_PATH"])
        return jsonify({"id": task_id, "title": clean_title}), 201

    @app.delete("/tasks/<int:task_id>")
    def delete_task(task_id: int):
        with closing(sqlite3.connect(app.config["DB_PATH"])) as conn:
            cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            conn.commit()
            if cursor.rowcount == 0:
                return jsonify({"error": "Завдання не знайдено"}), 404

        export_tasks(app.config["DB_PATH"], app.config["JSON_PATH"])
        return jsonify({"deleted": task_id}), 200

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)