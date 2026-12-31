class Figure:
    FIGURES = ["квадрат", "прямокутник", "трикутник"]

    def __init__(self, figure_type: str, length: int) -> None:
        assert length > 0, "Довжина має бути більшою за 0!"
        assert figure_type in self.FIGURES, "Невідомий тип фігури"
        self.type = figure_type
        self.length = length

    @property
    def get_figure_type(self) -> str:
        return self.type

    @property
    def get_figure_length(self) -> int:
        return self.length


if __name__ == "__main__":  # pragma: no cover
    figure1 = Figure("квадрат", 5)
    figure2 = Figure("прямокутник", 10)
    figure3 = Figure("трикутник", 3)

    print(figure1.get_figure_type)
    print(figure1.get_figure_length)

    print(figure2.get_figure_type)
    print(figure2.get_figure_length)

    print(figure3.get_figure_type)
    print(figure3.get_figure_length)