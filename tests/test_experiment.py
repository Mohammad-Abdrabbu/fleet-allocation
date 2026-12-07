import csv

from fleet.allocators import GreedyNearest, RoundRobin, SequentialAuction
from fleet.experiment import FIELDS, Scenario, make_scenario, run_one, run_sweep, write_csv
from fleet.grid import Grid
from fleet.world import Task, load_grid

WAREHOUSE = load_grid("maps/warehouse.txt")


# ---- scenarios: same inputs for every allocator (§1 rule 1) -------------------

def test_make_scenario_is_reproducible_and_valid():
    a = make_scenario(WAREHOUSE, n_robots=4, n_tasks=6, seed=3)
    assert a == make_scenario(WAREHOUSE, n_robots=4, n_tasks=6, seed=3)
    assert a != make_scenario(WAREHOUSE, n_robots=4, n_tasks=6, seed=4)
    assert a.seed == 3 and len(a.starts) == 4 and len(a.tasks) == 6
    assert len(set(a.starts)) == 4                                   # no two robots share a start
    assert all(WAREHOUSE.passable(c) for c in a.starts)


# ---- one run ---------------------------------------------------------------------

def test_run_one_reproduces_section3_worked_example():
    # auction theory §3: A at 0, B at 10, SSI-minisum → finish 8, distance 10
    corridor = Grid(["..........."])
    sc = Scenario(seed=0, starts=((0, 0), (0, 10)),
                  tasks=(Task(0, (0, 5), (0, 6)), Task(1, (0, 1), (0, 0)), Task(2, (0, 9), (0, 10))))
    row = run_one(corridor, sc, SequentialAuction("minisum"))
    assert row == {"allocator": "ssi-minisum", "robots": 2, "seed": 0,
                   "finish": 8, "distance": 10, "completed": 3}


def test_run_one_starts_fresh_every_time():
    # §1 Q1: no leftover state. The same run twice must give the same row.
    sc = make_scenario(WAREHOUSE, n_robots=3, n_tasks=8, seed=1)
    allocator = GreedyNearest()
    assert run_one(WAREHOUSE, sc, allocator) == run_one(WAREHOUSE, sc, allocator)


def test_run_one_completes_every_task():
    sc = make_scenario(WAREHOUSE, n_robots=5, n_tasks=12, seed=2)
    for allocator in (RoundRobin(), GreedyNearest(), SequentialAuction("minisum"), SequentialAuction("minimax")):
        assert run_one(WAREHOUSE, sc, allocator)["completed"] == 12


# ---- the sweep (§1 rules 2 and 3) -------------------------------------------------

def test_sweep_covers_every_combination_in_order():
    allocators = [RoundRobin(), GreedyNearest()]
    rows = run_sweep(WAREHOUSE, allocators, robot_counts=[3, 4], seeds=[0, 1, 2], n_tasks=5)
    assert len(rows) == 2 * 2 * 3                                     # allocators × sizes × seeds
    keys = [(r["robots"], r["seed"], r["allocator"]) for r in rows]
    assert keys[:4] == [(3, 0, "round-robin"), (3, 0, "greedy-nearest"),
                        (3, 1, "round-robin"), (3, 1, "greedy-nearest")]


# ---- raw data to disk (§1 rule 4) --------------------------------------------------

def test_write_csv_round_trip(tmp_path):
    rows = run_sweep(WAREHOUSE, [RoundRobin()], robot_counts=[3], seeds=[0, 1], n_tasks=4)
    out = tmp_path / "sub" / "results.csv"                            # the folder doesn't exist yet
    write_csv(rows, out)
    with open(out, newline="") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == FIELDS
        back = list(reader)
    assert len(back) == 2
    assert back[0]["allocator"] == "round-robin" and back[0]["seed"] == "0"   # CSV gives text back