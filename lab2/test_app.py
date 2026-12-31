import pytest
from app import Figure


# Заготовка: квадрат довжиною 10
@pytest.fixture
def square_10():
    return Figure("квадрат", 10)


# Заготовка на весь файл (scope="module")
@pytest.fixture(scope="module")
def allowed_figures():
    return Figure.FIGURES


# 1. Тест усіх дозволених фігур зі списку
@pytest.mark.parametrize("figure", Figure.FIGURES)
def test_allowed_figure(figure):
    assert Figure(figure, 1).type == figure


# 2. Два тести для квадрата 10 + наклейка "unit"
@pytest.mark.unit
def test_square_10_type(square_10):
    assert square_10.type == "квадрат"


@pytest.mark.unit
def test_square_10_length(square_10):
    assert square_10.get_figure_length == 10


# 3. Два тести, які використовують спільну заготовку
def test_has_triangle(allowed_figures):
    assert "трикутник" in allowed_figures


def test_has_square(allowed_figures):
    assert "квадрат" in allowed_figures


# 4. Перевірка неправильних типів фігур
@pytest.mark.parametrize("bad_type", ["неіснуюча", "", 123, None])
def test_invalid_type(bad_type):
    with pytest.raises(AssertionError):
        Figure(bad_type, 5)


# 5. Перевірка неправильної довжини
@pytest.mark.parametrize("bad_length", [0, -1, "5", 2.5, None])
def test_invalid_length(bad_length):
    with pytest.raises(AssertionError):
        Figure("квадрат", bad_length)