**Звіт до роботи** 

Тема: згідно теми

Мета роботи: згідно теми

*Виконання роботи*

*Результати виконання завдання*

## 1. Встановлення pytest
Встановив бібліотеку у віртуальне середовище `.venv` командою:
```bash
pip install pytest
```

## 2. Результат запуску всіх тестів (`pytest -v`)
```text
![alt text](image-1.png)
```

## 3. Різниця між `unittest.TestCase` та функцією `pytest`
У `unittest` кожен тест треба загортати в клас (успадкований від `unittest.TestCase`) і писати спеціальні команди на кшталт `self.assertEqual()`. У `pytest` простіше: достатньо звичайної функції з назвою `test_...` і стандартного Python-слова `assert`, а готові дані зручно виносити у fixtures.

## 4. Приклад параметризації, fixture та маркера
```python
@pytest.mark.parametrize("figure", Figure.FIGURES)
def test_allowed_figure(figure):
    assert Figure(figure, 1).type == figure

@pytest.fixture
def square_10():
    return Figure("квадрат", 10)

@pytest.mark.unit
def test_square_10_type(square_10):
    assert square_10.type == "квадрат"
```

## 5. Запуск лише тестів із маркером `unit`
```text
![alt text](image-2.png)
```

## 6. Навмисна поломка тесту (`pytest -x --tb=short`)
Тимчасово змінив `"квадрат"` на `"трикутник"` у тесті `test_square_10_type` і запустив `pytest -x --tb=short`:
```text
![alt text](image-3.png)
```
Прапорець `-x` зупинив перевірку одразу після першого зламаного тесту, а `--tb=short` показав тільки коротку суть помилки без зайвого тексту.

## Відповідь на контрольні питання 
1. У pytest тести пишуться як звичайні функції з префіксом test_ і перевіряються через стандартний assert, тоді як у unittest.TestCase потрібно створювати клас і використовувати методи на кшталт self.assertEqual().

2. Запускає ту саму тестову функцію кілька разів із різними наборами вхідних даних.

3. Визначає, скільки разів повторно використовується fixture (function, class, module, package, session). Типове значення function створює її окремо для кожного тесту, тому тести залишаються ізольованими; ширший scope може зробити їх залежними один від одного, якщо вони змінюватимуть спільний стан.

4. Через контекстний менеджер with pytest.raises(ТипПомилки): (наприклад, pytest.raises(ValueError) або pytest.raises(AssertionError)).




