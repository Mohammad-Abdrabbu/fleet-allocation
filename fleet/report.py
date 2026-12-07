"""Summarise raw results: mean ± std per (allocator, fleet size), as Markdown tables."""
from __future__ import annotations

import csv
import statistics
from pathlib import Path


def load_rows(path: str | Path) -> list[dict]:
    """Read results.csv back with real types: robots, seed, finish, completed → int;
    distance → float; allocator stays a string."""
    with open(path) as f:
        reader = csv.DictReader(f)
        rows = []
        for row in reader:
            rows.append({
                "allocator": row["allocator"],
                "robots": int(row["robots"]),
                "seed": int(row["seed"]),
                "finish": int(row["finish"]),
                "distance": float(row["distance"]),
                "completed": int(row["completed"]),
            })
    return rows



def summarize(rows: list[dict]) -> list[dict]:
    """One dict per (allocator, robots) group, with keys:
    allocator, robots, runs, finish_mean, finish_std, distance_mean, distance_std.
    Use statistics.mean and statistics.stdev (§2: the n − 1 version)."""

    groups: dict[tuple[str, int], list[dict]] = {}
    for row in rows:
        key = (row["allocator"], row["robots"])
        groups.setdefault(key, []).append(row)
    summary = []
    for (allocator, robots), group_rows in groups.items():
        finish_values = [r["finish"] for r in group_rows]
        distance_values = [r["distance"] for r in group_rows]
        summary.append({
            "allocator": allocator,
            "robots": robots,
            "runs": len(group_rows),
            "finish_mean": statistics.mean(finish_values),
            "finish_std": statistics.stdev(finish_values) if len(finish_values) > 1 else 0.0,
            "distance_mean": statistics.mean(distance_values),
            "distance_std": statistics.stdev(distance_values) if len(distance_values) > 1 else 0.0,
        })
    return summary


def markdown_table(summary: list[dict], metric: str) -> str:
    """metric is "finish" or "distance". Header: | allocator | 3 robots | 4 robots | … |
    then |---| for every column, then one row per allocator (first-appearance order),
    each cell f"{mean:.1f} ± {std:.1f}". Lines joined by "\\n", no trailing newline."""
    allocators = []
    robots_set = set()
    for row in summary:
        if row["allocator"] not in allocators:
            allocators.append(row["allocator"])
        robots_set.add(row["robots"])
    robots_list = sorted(robots_set)
    header = "| allocator | " + " | ".join(f"{r} robots" for r in robots_list) + " |"
    separator = "|---" * (len(robots_list) + 1) + "|"
    rows = [header, separator]
    for allocator in allocators:
        row_cells = [allocator]
        for robots in robots_list:
            matching_rows = [r for r in summary if r["allocator"] == allocator and r["robots"] == robots]
            if matching_rows:
                r = matching_rows[0]
                mean = r[f"{metric}_mean"]
                std = r[f"{metric}_std"]
                cell_text = f"{mean:.1f} ± {std:.1f}"
            else:
                cell_text = "N/A"
            row_cells.append(cell_text)
        rows.append("| " + " | ".join(row_cells) + " |")
    return "\n".join(rows)