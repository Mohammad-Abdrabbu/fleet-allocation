"""Task allocators. Each one assigns every task to a robot via world.assign()."""
from __future__ import annotations

import math
from abc import ABC, abstractmethod

from fleet.astar import astar
from fleet.grid import Cell, Grid
from fleet.world import Task, World, Robot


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


def marginal_cost(grid: Grid, robot: Robot, task: Task) -> float:
    """ what this task ADDS to the robot's route, appended at the end of its queue.
    = path_cost(robot's end_pos → pickup) + path_cost(pickup → drop)."""
    return path_cost(grid, robot.end_pos(), task.pickup) + path_cost(grid, task.pickup, task.drop)


def route_length(grid: Grid, robot: Robot) -> float:
    """Length of the robot's whole queued route: from robot.pos through every queued
    task in order (approach + delivery each), each one starting where the last dropped off.
    Allocation happens before run(), so no task is in progress yet."""
    length = 0.0
    pos = robot.pos 
    for task in robot.queue:
        length += path_cost(grid, pos, task.pickup)
        length += path_cost(grid,task.pickup,task.drop)
        pos = task.drop
    return length


class SequentialAuction(Allocator):
    def __init__(self, rule: str = "minisum") -> None:
        if rule not in ("minisum", "minimax"):
            raise ValueError(f"unknown bidding rule: {rule}")
        self.rule = rule
        self.name = f"ssi-{rule}"
        self.winning_bids: list[float] = []        # filled by allocate(), in order of winning

    def bid(self, grid: Grid, robot: Robot, task: Task) -> float:
        """minisum: the marginal cost.  minimax: route_length + marginal cost."""
        if self.rule == "minisum":
            return marginal_cost(grid, robot, task)
        else:
            return route_length(grid, robot) + marginal_cost(grid, robot, task)

    def allocate(self, world: World, tasks: list[Task]) -> None:
        """rounds until no task is left. Each round, every robot bids on every
        remaining task; the single lowest bid wins. Ties → lower task id, then lower robot id."""
        self.winning_bids = []
        unassigned = list(tasks)
        while unassigned:
            best = None
            for task in unassigned:
                for robot in world.robots:
                    key = (self.bid(world.grid, robot, task), task.id, robot.id)
                    if best is None or key < best[0]:
                        best = (key, task, robot)
            if best[0][0] == math.inf:
                raise ValueError(f"task {best[1].id} unreachable by any robot")
            world.assign(best[2].id, best[1])
            self.winning_bids.append(best[0][0])
            unassigned.remove(best[1])