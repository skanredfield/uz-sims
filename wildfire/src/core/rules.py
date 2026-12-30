import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), "neighborhood"))

import random

from cell import Cell, CellType
from grid import Grid
from config import Config
from neighborhood.von_neumann import VonNeumannNeighborhood
from neighborhood.moore import MooreNeighborhood


def burn(cell: Cell, grid: Grid, config: Config, timestep: float) -> list[Cell]:
    # print(f"Cell ({cell.row}, {cell.col}) has {cell.fuel01} fuel left and {cell.burn_progress01} burn progress")
    burning_neighbors = []

    match(cell.type):
        case CellType.FIRE:
            if cell.burn_progress01 >= 0.7:
                cell.set_type(CellType.CINDER)
            else:
                burning_neighbors = propagate(cell, grid, config)
        case CellType.CINDER:
            if cell.burn_progress01 >= 1.0:
                cell.set_type(CellType.ASH)
            # burning_neighbors.append(cell)
        case _:
            pass

    if cell.type == CellType.FIRE or cell.type == CellType.CINDER:
        cell.fuel01 -= 0.1 * timestep
        if cell.fuel01 <= 0:
            cell.fuel01 = 0.0
        cell.burn_progress01 = 1.0 - cell.fuel01 / cell.initial_fuel01
        burning_neighbors.append(cell)

    return burning_neighbors


def propagate(cell: Cell, grid: Grid, config: Config) -> list[Cell]:
        neighbors = []
        burning_neighbors = []
        if config.use_von_neumann:
            neighbors = VonNeumannNeighborhood.get_neighborhood(cell.row, cell.col, grid)
        else:
            neighbors = MooreNeighborhood.get_neighborhood(cell.row, cell.col, grid)

        ignition_probability = 1.0
        if not config.is_deterministic:
            ignition_probability = random.random()

        for n in neighbors:
            if n.fuel01 > 0.0 and n.type != CellType.FIRE and ignition_probability > 0.5:
                n.set_type(CellType.FIRE)
                burning_neighbors.append(n)

        return burning_neighbors
