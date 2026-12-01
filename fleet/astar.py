"""A* search on a Grid."""
from __future__ import annotations
import heapq
from itertools import count
from typing import Callable

from fleet.grid import Cell, Grid


def manhattan(a: Cell, b: Cell) -> int:
    """|Δrow| + |Δcol|. Admissible on our grid (grid search §6)."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def reconstruct_path(came_from: dict[Cell, Cell | None], goal: Cell) -> list[Cell]:
    """Follow came_from links back from goal until a cell whose link is None
    (the start), then return the cells in start → goal order."""
    path = [goal]
    while (cell := came_from[path[-1]]) is not None:
        path.append(cell)
    path.reverse()
    return path

def astar(
        grid: Grid,
        start: Cell,
        goal: Cell,
        heuristic: Callable[[Cell, Cell], int] = manhattan,
) -> tuple[list[Cell], float] | None:
    """ Chepest path from start to goal. 
    
    Returns (path,cost), with path including both start and goal,
    or None if the goal cannot be reached.
    start == goal returns ([start], 0.0).
    """

    best_g = {start: 0.0}                             # best g score for each cell
    came_from = {start: None}                                 # best path to each cell
    frontier = []                                     # this search's own to-do list
    tie = count()                                     # tie-breaker for equal f
    heapq.heappush(frontier, (heuristic(start, goal), next(tie), 0.0, start))  # f = g + h
    while frontier:
        f, _, g, cell = heapq.heappop(frontier)          # the entry with the lowest f
        if g > best_g[cell]:                               # if this is not the best g, skip it
            continue
        if cell == goal:                                      # if we reached the goal, return the path
            return reconstruct_path(came_from, goal), g
        for neighbor in grid.neighbors(cell):
            new_g = g + grid.cost(neighbor)                 # cost to neighbor
            if neighbor not in best_g or new_g <best_g[neighbor]:  # if this path to neighbor is better than any previous one
                best_g[neighbor] = new_g
                came_from[neighbor] = cell
                f = new_g + heuristic(neighbor, goal)
                heapq.heappush(frontier, (f, next(tie), new_g, neighbor))
    return None  # if we exhaust the frontier without finding the goal 

