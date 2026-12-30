from collections import deque

from cell import Cell, CellType
from config import Config
from grid import Grid
from grid_generator import GridGenerator
from rules import burn


class Engine:

    def __init__(self):
        self._update_queue: list[Cell] = deque()
        self._buffer_list: list[Cell] = []
        self._initial_updateables_gathered = False

#region TEST_CODE

    def init_small_test_grid(self) -> Grid:
        grid = GridGenerator.generate_empty(10, 10)
        grid.set_cell_type(5, 5, CellType.FIRE)

        grid.set_cell_type(4, 4, CellType.FOREST)
        grid.set_cell_type(4, 5, CellType.FOREST)
        grid.set_cell_type(4, 6, CellType.FOREST)
        grid.set_cell_type(5, 4, CellType.FOREST)
        grid.set_cell_type(5, 6, CellType.FOREST)
        grid.set_cell_type(6, 4, CellType.FOREST)
        grid.set_cell_type(6, 5, CellType.FOREST)
        grid.set_cell_type(6, 6, CellType.FOREST)

        # grid.set_cell_type(2, 0, CellType.FIRE)
        # grid.set_cell_type(0, 2, CellType.ASH)

        return grid

#endregion

    def init_grid(self, width: int, height: int) -> Grid:
        grid = GridGenerator.generate_empty(width, height)
        return grid

    def gather_initial_updateables(self, grid: Grid):
        # if not self._initial_updateables_gathered:
        for cell in grid._cells:
            if cell.fuel01 >= 0 and (cell.type == CellType.FIRE or cell.type == CellType.CINDER):
                self._update_queue.append(cell)
        self._initial_updateables_gathered = True
        # else:
        #     raise RuntimeError("gather_initial_updateables must not be called more than once and should especially be avoided in a loop.")

    def gather_runtime_updateables(self):
        for cell in self._buffer_list:
            self._update_queue.append(cell)
        self._buffer_list.clear()

    def gather_updateable(self, grid: Grid):
        for cell in grid._cells:
            if cell.fuel01 >= 0.0:
                if cell.type == CellType.FIRE or cell.type == CellType.CINDER:
                    self._update_queue.append(cell)

    # note that this function traverses through all updateable cells before it finishes the loop
    def sim_advance_state(self, grid: Grid, config: Config, dt: float) -> bool:
        is_any_fuel_left = False
        while len(self._update_queue) > 0:
            cell = self._update_queue.pop()
            is_any_fuel_left = True
            self._buffer_list += burn(cell, grid, config, dt)
        
        return is_any_fuel_left


