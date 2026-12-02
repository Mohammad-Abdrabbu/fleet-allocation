"""Task allocators. Each one assigns every task to a robot via world.assign()."""
from __future__ import annotations

import math
from abc import ABC, abstractmethod

from fleet.astar import astar
from fleet.grid import Cell, Grid
from fleet.world import Task, World


def path_cost(grid: Grid, a: Cell, b: Cell) -> float:
    """A* cost from a to b, or math.inf if b can't be reached."""
    result = astar(grid,a,b)
    return result[1] if result is not None else math.inf

class Allocator(ABC):
    """The shared interface. Every allocator is one of these."""
    name: str = "base"

    @abstractmethod
    def allocate(self, world: World, tasks: list[Task]) -> None:
        """Assign every task, in the order given, with world.assign(robot_id, task)."""

class RoundRobin(Allocator):
    name = "round-robin"

    def allocate(self, world: World, tasks: list[Task]) -> None:
        """Task i → robot i % (number of robots). Ignores positions on purpose."""
        for i, task in enumerate(tasks):
            world.assign(i % len(world.robots), task)



class GreedyNearest(Allocator):
    name = "greedy-nearest"

    def allocate(self, world: World, tasks: list[Task]) -> None:
        """For each task in order: the robot with the lowest path_cost from its
        end_pos() to the task's pickup gets it. Ties → lowest robot id.
        If no robot can reach it (every cost is inf), raise ValueError."""
        # for each task:
        #     best_id, best_cost = None, math.inf
        #     for each robot: cost = path_cost(...); if strictly cheaper → remember it
        #     no best_id? → raise ValueError
        #     world.assign(best_id, task)

        for task in tasks:
            best_id, best_cost = None, math.inf
            for robot in world.robots:
                cost = path_cost(world.grid, robot.end_pos(), task.pickup)
                if cost < best_cost:
                    best_id, best_cost = robot.id, cost
            if best_id is None:
                raise ValueError(f"task {task.id} unreachable by any robot")
            world.assign(best_id, task)
