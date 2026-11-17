import sys
from typing import ClassVar

from PySide6.QtCore import Qt, Signal, Slot
from PySide6.QtGui import QBrush, QColor, QMouseEvent, QPainter, QPaintEvent, QPen
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)


class _CellsGridWidget(QWidget):

    mouse_click_signal = Signal(str)

    def __init__(self, num_rows: int, num_cols: int, gap_size: float):
        super().__init__()

        self.num_rows = num_rows
        self.num_cols = num_cols
        self.gap_size = gap_size
        self.double_gap_size = gap_size * 2

        self.cell_colors = []
        for i in range(self.num_rows):
            self.cell_colors.append([])
            for _ in range(self.num_cols):
                self.cell_colors[i].append("#B3EF69")

        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def setCellColor(self, row: int, col: int, color: str) -> None:
        self.cell_colors[row][col] = color

    def requestUpdate(self) -> None:
        self.update()

    def paintEvent(self, event: QPaintEvent):
        painter = QPainter(self)

        pen = QPen(QColor("#775F62"), 1, Qt.PenStyle.SolidLine)
        painter.setPen(pen)

        brush = QBrush(Qt.BrushStyle.SolidPattern)

        self.cell_width_w_gaps = int(self.width() / (self.num_cols))
        self.cell_height_w_gaps = int(self.height() / (self.num_rows))
        self.cell_width_wout_gaps = self.cell_width_w_gaps - self.double_gap_size
        self.cell_height_wout_gaps = self.cell_height_w_gaps - self.double_gap_size
        
        for i in range(self.num_cols):
            x = i * self.cell_width_w_gaps
            for j in range(self.num_rows):
                y = j * self.cell_height_w_gaps
                brush.setColor(QColor(self.cell_colors[j][i]))
                painter.setBrush(brush)
                painter.drawRect(x + self.gap_size, y + self.gap_size, 
                                 self.cell_width_wout_gaps, self.cell_height_wout_gaps
                )

        painter.end()

    def mousePressEvent(self, event: QMouseEvent):
        board_width = self.num_cols * (self.cell_width_w_gaps)
        board_height = self.num_rows * (self.cell_height_w_gaps)

        row = int(event.y() / board_height * self.num_rows)
        col = int(event.x() / board_width * self.num_cols)

        # NOTE: the code below allow determining when clicking on a cell or on a gap
        curr_cell_limit_left_x = int(self.cell_width_w_gaps * (col) + self.gap_size)
        curr_cell_limit_right_x = int(self.cell_width_w_gaps * (col) + self.cell_width_wout_gaps + self.gap_size)
        curr_cell_limit_top_y = int(self.cell_height_w_gaps * (row) + self.gap_size)
        curr_cell_limit_bottom_y = int(self.cell_height_w_gaps * (row) + self.cell_height_wout_gaps + self.gap_size)

        if event.x() < curr_cell_limit_left_x or event.x() > curr_cell_limit_right_x \
        or event.y() < curr_cell_limit_top_y or event.y() > curr_cell_limit_bottom_y:
            self.mouse_click_signal.emit(f"""Row/col ({row}, {col}) outside of 
                ({curr_cell_limit_left_x}, {curr_cell_limit_right_x}; {curr_cell_limit_top_y}, {curr_cell_limit_bottom_y}) 
                when clicking ({event.x()}, {event.y()})---
                cell size [{self.cell_width_wout_gaps}x{self.cell_height_wout_gaps}]vs[{self.cell_width_w_gaps}x{self.cell_height_w_gaps}]""".replace("\n", "").replace("\r", ""))
        else:
            self.mouse_click_signal.emit(f"Mouse clicked at pixel ({event.x()}, {event.y()}) -> row/col ({row}, {col})")

        return super().mousePressEvent(event)

        
class _MainWindow(QMainWindow):

    def __init__(self, grid: _CellsGridWidget):
        super().__init__()

        self.setWindowTitle("Wildfire")
        self.resize(1000, 800)

        layout = QVBoxLayout()

        topPanel = QHBoxLayout()
        topPanel.addWidget(QLabel("Forest Fire Simulation"))
        topPanel.addWidget(QLabel("Barrier budget"))
        topPanel.addWidget(QLabel("Trees saved"))

        layout.addLayout(topPanel)

        centralPanel = QHBoxLayout()
        rightPanel = QVBoxLayout()
        rightPanel.setAlignment(Qt.AlignmentFlag.AlignTop)
        gridLayout = QVBoxLayout()
        gridLayout.addWidget(grid)
        centralPanel.addLayout(gridLayout)
        centralPanel.addLayout(rightPanel)
        layout.addLayout(centralPanel)

        grid.mouse_click_signal.connect(self.onCellClicked)

        rightPanel.addWidget(QPushButton("Assign smth..."))

        bottomPanel = QVBoxLayout()
        bottomUpperSubPanel = QHBoxLayout()
        bottomLowerSubPanel = QHBoxLayout()
        bottomPanel.addLayout(bottomUpperSubPanel)
        bottomPanel.addLayout(bottomLowerSubPanel)

        self.infoLabel = QLabel("Info text goes here...", margin=10)
        bottomUpperSubPanel.addWidget(self.infoLabel)

        combobox = QComboBox()
        combobox.addItems(["One", "Two", "Three"])
        bottomLowerSubPanel.addWidget(combobox)

        bottomLowerSubPanel.addWidget(QPushButton("Start Simulation"))
        bottomLowerSubPanel.addWidget(QPushButton("Stop"))
        layout.addLayout(bottomPanel)

        widget = QWidget()
        widget.setLayout(layout)
        self.setCentralWidget(widget)

    @Slot(str)
    def onCellClicked(self, val):
        self.infoLabel.setText(val)

    def closeEvent(self, event):
        # FIXME: need to insure a proper handling of premature quitting
        # if self.worker_thread.isRunning():
        #     self.worker_thread.quit() 
        #     self.worker_thread.wait() 
            
        event.accept()


class QTRenderer:

    # TODO: find a proper place for the color map like this
    mapping: ClassVar[dict[int, tuple[str, str, str]]] = {
        1: (" ", "white", "#000000"),
        2: ("O", "white", "#DDDEDB"),
        3: ("T", "white", "#B3EF69"),
        4: ("F", "white", "#DE3308"),
        5: ("C", "white", "#2F302D"),
        6: ("A", "white", "#72746F"),
    }

    def __init__(self):
        # self.grid = QVBoxLayout()
        # self.grid.setSize(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        # self.grid.setSpacing(5)
        self.initialized = False

    def _create_qt_grid(self, list2d: list[list[int]], spacing: int) -> QGridLayout:
        self._window_based_buttons_grid = _CellsGridWidget(len(list2d), len(list2d[0]), spacing)
        # for row in range(len(list2d)):
            # for col in range(len(list2d[row])):
                # char, fg, bg = QTRenderer.mapping.get(list2d[row][col], ("-", "white", "black"))
                # if not self.initialized:
                    # self.grid.addWidget(_ColorButton(char, fg, bg), row, col)
                # else:
                
                    # widget = self.grid.itemAtPosition(row, col).widget()
                    # widget.setText(char)
                    # widget.setStyleSheet(_ColorButton.getStyleString(fg, bg))

        self.initialized = True

    # TODO: implement cell state visual update
    def _update_cells(self, list2d: list[list[int]]) -> None:
        for row in range(len(list2d)):
            for col in range(len(list2d[row])):
                char, fg, bg = QTRenderer.mapping.get(list2d[row][col], ("-", "white", "black"))
                self._window_based_buttons_grid.setCellColor(row, col, bg)
        self._window_based_buttons_grid.requestUpdate()

    def render_grid(self, list2d: list[list[int]], spacing: int = 3):
        app = QApplication.instance()
        if not app:
            app = QApplication(sys.argv)

        self._create_qt_grid(list2d, spacing)
        window = _MainWindow(self._window_based_buttons_grid)
        window.show()
        sys.exit(app.exec())
        
    def refresh_grid(self, list2d: list[list[int]]):
        # TODO: not slow, but needs optimizing
        self._update_cells(list2d)
        # self._create_qt_grid(list2d)

    def finalize_rendering(self):
        pass



