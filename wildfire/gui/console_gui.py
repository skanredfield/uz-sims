import logging

from typing import ClassVar

from textual.app import App, ComposeResult
from textual.containers import Grid, ScrollableContainer
from textual.widgets import Static
from textual.logging import TextualHandler


logging.basicConfig(
    level="NOTSET",
    handlers=[TextualHandler()],
)


class _CellsGridWidget(Grid):
    DEFAULT_CSS = """
        _CellsGridWidget {
            grid-gutter: 0 0;
            grid-columns: auto;
            grid-rows: auto;
            width: auto;
            height: auto;
        }
        _CellsGridWidget .square {
            border: outer $panel;
            content-align: center bottom;
            width: 10;
            height: 10;
            background: #222222;
        }
    """

    def __init__(self, rows: int, cols: int, **kwargs) -> None:
        super().__init__(**kwargs)
        self.rows = rows
        self.cols = cols
        self.cells: dict[tuple[int, int], Static] = {}

    def compose(self) -> ComposeResult:
        for row in range(self.rows):
            for col in range(self.cols):
                square = Static(classes="square")
                self.cells[(row, col)] = square
                yield square

    def on_mount(self) -> None:
        self.styles.grid_size_columns = self.cols
        self.styles.grid_size_rows = self.rows
        self.styles.grid_columns = "7"
        self.styles.grid_rows = "4"

    def set_cell(self, row: int, col: int, char: str, fg_color: str, bg_color: str) -> None:
        if (row, col) in self.cells:
            cell = self.cells[(row, col)]
            cell.content = char
            cell.styles.color = fg_color
            cell.styles.background = bg_color

    def update_many(self, changes: dict[tuple[int, int], str]) -> None:
        raise NotImplementedError("Enable when ready to replace update_all with this function.")
        for (row, col), color in changes.items():
            self.set_cell(row, col, color)


class _ConsoleGrid(App):

    def __init__(self, rows: int, cols: int) -> None:
        super().__init__()
        self.rows = rows
        self.cols = cols
        self.grid: _CellsGridWidget

    def compose(self) -> ComposeResult:
        logging.debug("_ConsoleGrid: Creating the grid...")

        self.grid = _CellsGridWidget(rows=self.rows, cols=self.cols)
        with ScrollableContainer() as self.scroller:
            yield self.grid

    def update_cell(self, row: int, col: int, char: str, fg_color: str, bg_color: str) -> None:
        self.grid.set_cell(row, col, char, fg_color, bg_color)


class ConsoleRenderer:

    # TODO: merge with the QT table and move somewhere else
    mapping: ClassVar[dict[int, tuple[str, str, str]]] = {
        1: (" ", "white", "black"),
        2: ("O", "black", "white"),
        3: ("T", "black", "green"),
        4: ("F", "black", "red"),
        5: ("C", "white", "black"),
        6: ("A", "black", "white"),
    }

    def __init__(self):
        pass

    def _create_console_grid(self, list2d: list[list[int]]):
        self.grid = _ConsoleGrid(len(list2d), len(list2d[0]))

        # for row in range(len(list2d)):
        #     for col in range(len(list2d[0])):
        #         char, fg, bg = ConsoleRenderer.mapping.get(list2d[row][col], ("-", "dim white", "on black"))
        #         self.grid.update_cell(row, col, bg)

    def _update_console_grid(self, list2d: list[list[int]]):
        logging.debug("ConsoleRenderer: Refreshing the grid...")
        for row in range(len(list2d)):
            for col in range(len(list2d[0])):
                char, fg, bg = ConsoleRenderer.mapping.get(list2d[row][col], ("-", "white", "black"))
                self.grid.update_cell(row, col, char, fg, bg)

    def render_grid(self, list2d: list[list[int]]):
        self._create_console_grid(list2d)
        self.grid.run()
        
    def refresh_grid(self, list2d: list[list[int]]):
        self.grid.call_from_thread(self._update_console_grid, (list2d))

    def finalize_rendering(self):
        pass

