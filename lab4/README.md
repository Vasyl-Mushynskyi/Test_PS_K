 # Лабораторна робота 4: Інтеграційне тестування

## Мета роботи
Опанувати інтеграційне тестування Flask-застосунку: перевірити повну взаємодію між HTTP-маршрутами, бізнес-логікою валідації, базою даних SQLite та файловою системою (експорт у JSON) без використання mock-об'єктів — на основі ізольованих тимчасових ресурсів через fixture `tmp_path`.

## 1. Встановлення залежностей і запуск тестів
Робота виконувалася в активованому віртуальному середовищі `.venv` (через `pip`):

```powershell
pip install flask pytest
pytest -v
pytest test_app.py::test_create_task -v
```

## 2. Результат виконання тестів
**Повний запуск (`pytest -v`):**
```text
collected 12 items

test_app.py::test_create_task PASSED                                     [  8%]
test_app.py::test_list_tasks PASSED                                      [ 16%]
test_app.py::test_tasks_order_in_db PASSED                               [ 25%]
test_app.py::test_create_task_without_title PASSED                       [ 33%]
test_app.py::test_create_task_rejects_invalid_title[None] PASSED         [ 41%]
test_app.py::test_create_task_rejects_invalid_title[123] PASSED          [ 50%]
test_app.py::test_create_task_rejects_invalid_title[] PASSED             [ 58%]
test_app.py::test_create_task_rejects_invalid_title[   ] PASSED          [ 66%]
test_app.py::test_create_task_rejects_invalid_title[bad_title4] PASSED   [ 75%]
test_app.py::test_export_empty_list PASSED                               [ 83%]
test_app.py::test_corrupted_json_file PASSED                             [ 91%]
test_app.py::test_delete_task PASSED                                     [100%]

============================== 12 passed in 0.57s ==============================
```

**Запуск окремого тесту (`pytest test_app.py::test_create_task -v`):**
```text
collected 1 item

test_app.py::test_create_task PASSED                                     [100%]


============================== 1 passed in 0.10s ===============================
```

Усі 12 тестів пройшли успішно.
![alt text](image.png)
## 3. Компоненти, які взаємодіють у тестах

| Тест | Компоненти | Що перевіряється |
| --- | --- | --- |
| `test_create_task` | Flask (`POST /tasks`), валідація, SQLite, JSON-файл | Статус `201`, JSON-відповідь, запис у таблиці `tasks`, експорт у `tasks.json` |
| `test_list_tasks` | Flask (`GET /tasks`, `POST /tasks`), SQLite | Порожній список (`200`), а потім повернення створеного завдання |
| `test_tasks_order_in_db` | Flask (`POST /tasks`), SQLite | Збереження двох завдань і порядок вибірки `ORDER BY id ASC` |
| `test_create_task_without_title` | Flask (`POST /tasks`), валідація | Повернення `400`, якщо у JSON немає поля `title` |
| `test_create_task_rejects_invalid_title` | Flask (`POST /tasks`), валідація | Повернення `400` (а не `500`) для `None`, `123`, `""`, `"   "`, `["масив"]` |
| `test_export_empty_list` | SQLite, файлова система (`export_tasks`) | Коректний експорт порожнього списку `[]` у JSON-файл |
| `test_corrupted_json_file` | Файлова система (`load_exported_tasks`) | Безпечна обробка пошкодженого JSON-файла (повертається `[]`) |
| `test_delete_task` | Flask (`DELETE /tasks/<int:task_id>`), SQLite, JSON-файл | Видалення запису з БД і JSON (`200`), `404` для неіснуючого ID |

## 4. Приклади перевірок HTTP-відповіді, SQLite та JSON-файла

**Повний сценарій створення завдання (`test_create_task`):**
```python
# 1. Перевірка HTTP-відповіді
response = client.post("/tasks", json={"title": "Вивчити pytest"})
assert response.status_code == 201
assert response.get_json() == {"id": 1, "title": "Вивчити pytest"}

# 2. Перевірка запису в SQLite
with closing(sqlite3.connect(db_path)) as conn:
    rows = conn.execute("SELECT id, title FROM tasks").fetchall()
assert rows == [(1, "Вивчити pytest")]

# 3. Перевірка експорту у JSON-файл
saved = json.loads(json_path.read_text(encoding="utf-8"))
assert saved == [{"id": 1, "title": "Вивчити pytest"}]
```

**Видалення завдання (`test_delete_task`):**
```python
assert client.delete(f"/tasks/{first_id}").status_code == 200

with closing(sqlite3.connect(db_path)) as conn:
    rows = conn.execute("SELECT id, title FROM tasks ORDER BY id ASC").fetchall()
assert rows == [(second_id, "Залишити")]

saved = json.loads(json_path.read_text(encoding="utf-8"))
assert saved == [{"id": second_id, "title": "Залишити"}]
assert client.delete("/tasks/999").status_code == 404
```

**Обробка некоректного `title` (чому `{"title": 123}` міг спричиняти `500`):**
Без перевірки типу (`isinstance(title, str)`) виклик `title.strip()` для числа `123` завершувався помилкою `AttributeError: 'int' object has no attribute 'strip'`, через що сервер аварійно повертав HTTP `500`. Після додавання перевірки типу і непорожнього рядка всі некоректні значення (`null`, число, порожній рядок, пробіли, JSON-масив) коректно повертають HTTP `400`.

## 5. Рівні тестування
* **Юніт-тест** перевіряє окрему функцію ізольовано від інших частин програми.
* **Інтеграційний тест** перевіряє спільну роботу кількох компонентів (маршруту Flask, валідації, SQLite і файлової системи).
* **Системний тест** перевіряє програму в цілому — майже так, як нею користується кінцевий користувач.

## Контрольні питання

1. **Чим інтеграційний тест відрізняється від юніт-тесту?**  
   Юніт-тест перевіряє одну функцію або метод окремо, а інтеграційний — реальну взаємодію кількох компонентів (HTTP-маршруту, бізнес-логіки, бази даних і файлової системи) без їх заміни mock-об'єктами.

2. **Чому в тестах використовується `tmp_path`, а не робоча база?**  
   `tmp_path` створює окрему тимчасову папку для кожного тесту, яка автоматично видаляється після виконання. Це забезпечує ізоляцію тестів і гарантує, що реальні дані користувача не будуть змінені чи зіпсовані.

3. **Яку роль виконує `app.test_client()`?**  
   Надає вбудований тестовий HTTP-клієнт Flask, який дозволяє надсилати запити (`GET`, `POST`, `DELETE`) безпосередньо до маршрутів застосунку без запуску справжнього вебсервера.

4. **Які коди статусу HTTP має повертати застосунок для успіху й помилкових даних?**  
   * `200 OK` — успішне отримання списку (`GET /tasks`) або видалення завдання (`DELETE /tasks/<id>`);
   * `201 Created` — успішне створення нового завдання (`POST /tasks`);
   * `400 Bad Request` — відсутні або некоректні вхідні дані (наприклад, немає `title`, порожній рядок, `null`, число або масив);
   * `404 Not Found` — завдання із переданим ID не знайдено;
   * `500 Internal Server Error` свідчить про необроблену помилку сервера і не має виникати через некоректний ввід користувача.

## Висновок
Під час лабораторної роботи реалізовано та успішно виконано 12 інтеграційних тестів для Flask-застосунку. Перевірено повний сценарій проходження даних від HTTP-запиту до бази SQLite та JSON-файла в ізольованому середовищі `tmp_path`, а також коректну обробку граничних випадків (відсутній і некоректний `title`, порожній і пошкоджений JSON-файл, порядок записів у базі й маршрут видалення `DELETE /tasks/<int:task_id>`).