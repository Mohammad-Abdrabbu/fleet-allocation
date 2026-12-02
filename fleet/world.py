"""Grid world simulation: robots, pickup-and-delivery tasks, discrete time."""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from pathlib import Path

from fleet.astar import astar
from fleet.grid import Cell, Grid

def load_grid(path: str | Path) -> Grid:
    """Read a map file: one row per line, skip blank lines, strip whitespace."""
    cleaned_rows = []
    with open(path,'r',encoding='utf-8') as file:
        for line in file:
            cleaned_line=line.strip()
            if cleaned_line:
                cleaned_rows.append(cleaned_line)
    return Grid(cleaned_rows)
    
        


@dataclass(frozen=True)          # frozen: a task never changes once created
class Task:
    id: int
    pickup: Cell
    drop: Cell


@dataclass
class Robot:
    id: int
    pos: Cell
    queue: list[Task] = field(default_factory=list)   # tasks waiting, in order
    task: Task | None = None                          # the task being worked on now
    path: list[Cell] = field(default_factory=list)    # cells still to visit for that task
    distance: float = 0.0                             # total cost driven so far

    def is_idle(self) -> bool:
        """True if there is no current task and nothing queued."""
        return self.task is None and not self.queue

    def end_pos(self) -> Cell:
        """Where this robot will be once everything it has is done:
        the last queued task's drop; else the current task's drop; else where it stands."""
        if self.queue:
            return self.queue[-1].drop
        elif self.task:
            return self.task.drop
        else:
            return self.pos


def random_tasks(grid: Grid, n: int, seed: int) -> list[Task]:
    """n tasks with ids 0..n-1. Pickup and drop are two DIFFERENT passable cells.
    Same seed → same tasks, every time."""
    rng = random.Random(seed)
    passable_cells = [
        (row, col)
        for row in range(grid.height)
        for col in range(grid.width)
        if grid.passable((row, col))
    ]
    tasks: list[Task] = []
    for task_id in range(n):
        pickup, drop = rng.sample(passable_cells, 2)  # two DIFFERENT cells
        tasks.append(Task(task_id, pickup, drop))
    return tasks


class World:
    def __init__(self, grid: Grid, robots: list[Robot]) -> None:
        self.grid = grid
        self.robots = robots                                   # robots[i].id == i
        self.time = 0
        self.completed: list[tuple[int, int, int]] = []        # (task_id, robot_id, finish_time)

    def assign(self, robot_id: int, task: Task) -> None:
        """Append task to that robot's queue."""
        robot = self.robots[robot_id]
        robot.queue.append(task)


    def _plan_route(self, start: Cell, task: Task) -> list[Cell]:
        """Approach leg + delivery leg, each WITHOUT its first cell.
        Raise ValueError if either leg is unreachable (A* returned None)."""
        approach = astar(self.grid, start, task.pickup)
        if approach is None:
            raise ValueError(f"pickup {task.pickup} unreachable from {start}")
        delivery = astar(self.grid, task.pickup, task.drop)
        if delivery is None:
            raise ValueError(f"drop {task.drop} unreachable from {task.pickup}")
        return approach[0][1:] + delivery[0][1:]


    def _advance(self, robot: Robot) -> None:
        """One tick for one robot."""
        # 1. idle with a queue? → pop the FIRST queued task, make it robot.task,
        #    robot.path = self._plan_route(robot.pos, that task)
        # 2. cells left in robot.path? → take the first one, add grid.cost(it) to distance, move there
        # 3. working on a task AND path now empty? → it's done:
        #    append (task id, robot id, self.time + 1) to self.completed, clear robot.task
        if robot.task is None and robot.queue:
            robot.task = robot.queue.pop(0)
            robot.path = self._plan_route(robot.pos, robot.task)
        if robot.path:
            first_cell = robot.path.pop(0)
            robot.distance += self.grid.cost(first_cell)
            robot.pos = first_cell
        if robot.task and not robot.path:
            self.completed.append((robot.task.id, robot.id, self.time + 1))
            robot.task = None

            
    def step(self) -> None:
        """Advance every robot once, in list order, then time += 1."""
        for robot in self.robots:
            self._advance(robot)
        self.time += 1


    def done(self) -> bool:
        """True when every robot is idle."""
        return all(robot.is_idle() for robot in self.robots)


    def run(self, max_steps: int = 10_000) -> int:
        """Step until done() or max_steps; return the final time (= finishing time)."""
        for _ in range(max_steps):
            if self.done():
                break
            self.step()
        return self.time       


    def total_distance(self) -> float:
        """Sum of every robot's distance."""
        return sum(robot.distance for robot in self.robots)

    def render(self) -> str:
        """The map as text with each robot's id at its position, rows joined by newlines.
        Two or more robots in one cell show as '*'."""
        grid_copy = [list(row) for row in self.grid.rows]
        robot_positions: dict[Cell, list[int]] = {}

        for robot in self.robots:
            if robot.pos not in robot_positions:
                robot_positions[robot.pos] = []
            robot_positions[robot.pos].append(robot.id)

        for pos, ids in robot_positions.items():
            row, col = pos
            if len(ids) == 1:
                grid_copy[row][col] = str(ids[0])
            else:
                grid_copy[row][col] = '*'

        return '\n'.join(''.join(row) for row in grid_copy)