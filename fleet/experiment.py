"""Experiment harness: identical scenarios for every allocator, raw results to CSV."""
from __future__ import annotations

import csv
import random
from dataclasses import dataclass
from pathlib import Path

from fleet.allocators import Allocator
from fleet.grid import Cell, Grid
from fleet.world import Robot, Task, World, random_tasks

FIELDS = ["allocator", "robots", "seed", "finish", "distance", "completed"]


@dataclass(frozen=True)
class Scenario:
    seed: int
    starts: tuple[Cell, ...]        # robot i starts at starts[i]
    tasks: tuple[Task, ...]


def make_scenario(grid: Grid, n_robots: int, n_tasks: int, seed: int) -> Scenario:
    """Robot starts: n_robots DIFFERENT passable cells, chosen by a private random.Random(seed).
    Tasks: random_tasks(grid, n_tasks, seed). Same arguments → identical scenario."""
    rng = random.Random(seed)
    passable_cells = [
        (row, col)
        for row in range(grid.height)
        for col in range(grid.width)
        if grid.passable((row, col))]
    starts = tuple(rng.sample(passable_cells, n_robots))
    tasks = tuple(random_tasks(grid, n_tasks, seed))
    return Scenario(seed, starts, tasks)


def run_one(grid: Grid, scenario: Scenario, allocator: Allocator) -> dict:
    """One run on a FRESH World. Returns a dict with exactly the FIELDS keys:
    allocator (its name), robots (how many), seed, finish (run()'s result),
    distance (total), completed (how many tasks finished)."""
    # Build a fresh world
    robots = [Robot(i, start) for i, start in enumerate(scenario.starts)]
    world = World(grid, robots)

    # Hand out the tasks, then play the simulation
    allocator.allocate(world, list(scenario.tasks))
    finish = world.run()

    return {
        "allocator": allocator.name,
        "robots": len(robots),
        "seed": scenario.seed,
        "finish": finish,
        "distance": world.total_distance(),
        "completed": len(world.completed),
    }



def run_sweep(grid: Grid, allocators: list[Allocator], robot_counts, seeds, n_tasks: int) -> list[dict]:
    """For each robot count → for each seed: build ONE scenario, then run every allocator on it.
    Rows come back in that loop order."""
    sweeping_rows: list[dict] = []
    for n_robots in robot_counts:
        for seed in seeds:
            scenario = make_scenario(grid, n_robots, n_tasks, seed)
            for allocator in allocators:
                sweeping_rows.append(run_one(grid, scenario, allocator))
    return sweeping_rows
    
def write_csv(rows: list[dict], path: str | Path) -> None:
    """Write rows with a header line (FIELDS, in that order). Create the folder if it's missing."""
    main_path = Path(path)
    main_path.parent.mkdir(parents=True, exist_ok=True)
    with main_path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
        