"""Grid world: walls, bounds, 4-connected neighbours, move costs."""
from __future__ import annotations

Cell = tuple[int, int]          # (row, col)


class Grid:
    WALL = "#"

    def __init__(self, rows: list[str], costs: dict[Cell, float] | None = None) -> None:
        """rows: equal-length strings, '#' = wall, anything else = free.
        costs: optional cost of moving INTO a cell; cells not listed cost 1."""
        if not rows or any(len(r) != len(rows[0]) for r in rows):
            raise ValueError("rows must be non-empty and all the same length")
        self.rows = rows
        self.height = len(rows)
        self.width = len(rows[0])
        self.costs = costs or {}

    def in_bounds(self, cell: Cell) -> bool:
        """True if cell lies inside the grid."""
        row,col = cell
        return 0 <= row < self.height and 0 <= col < self.width

    def passable(self, cell: Cell) -> bool:
        """True if cell is not a wall. Assumes cell is in bounds."""
        row, col = cell
        return 0 <= row < self.height and 0 <= col < self.width and self.rows[row][col] != self.WALL

    def neighbors(self, cell: Cell) -> list[Cell]:
        """In-bounds, passable neighbours in the order up, down, left, right."""
        row, col = cell
        potential_neighbors = [
            (row - 1, col), # up
            (row + 1, col), # down
            (row, col - 1), # left
            (row, col + 1), # right
        ]
        return [
            (r,c) for r,c in potential_neighbors
            if self.in_bounds((r,c)) and self.passable((r, c))
        ]

    def cost(self, to_cell: Cell) -> float:
        """Cost of moving INTO to_cell (costs live on moves — grid search §1)."""
        return self.costs.get(to_cell, 1.0)
