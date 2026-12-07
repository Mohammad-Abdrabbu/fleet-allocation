# Fleet Task Allocation — auction-based allocation for a simulated robot fleet

A grid-world simulator for **multi-robot task allocation**: a fleet of robots receives
pickup-and-delivery tasks, an allocator decides which robot does which task, and every
robot plans its own routes with A*. Four allocators are compared on the same scenarios
across fleet sizes of 3–8 robots.

Built as an R&D prototype ahead of an application to the MSc Autonomous Systems at
Hochschule Bonn-Rhein-Sieg. The topic follows one of the programme's project areas,
*task planning, allocation and cooperative execution*.

## The problem

Robots carry one load at a time, each task needs one robot, and robots hold queues of
tasks. In the standard taxonomy (Gerkey & Matarić, 2004) this is **ST-SR-TA**, which
contains the travelling salesman problem as a special case and is NP-hard. Every
allocator here is therefore a heuristic.

## Allocators

| Allocator | Rule |
|---|---|
| `round-robin` | task *i* → robot *i* mod *n*. Ignores positions; the floor every allocator must beat |
| `greedy-nearest` | tasks in list order; each goes to the robot nearest its pickup, measured from where that robot will be once its queue is done |
| `ssi-minisum` | sequential single-item auction. Each round, every robot bids on every remaining task and the single lowest bid wins. Bid = **marginal cost**, the distance the task adds to the robot's route |
| `ssi-minimax` | the same auction. Bid = **the robot's whole route length including the task**, so a busy robot bids high and work spreads out |

The two auction variants follow the bidding rules described by Lagoudakis et al. (2005).
With MiniSum bids, the fleet's total distance equals the sum of the winning bids; a test
checks this.

## Results

Warehouse map (`maps/warehouse.txt`), 20 tasks, 10 random scenarios per fleet size.
Every allocator sees identical robot start positions and tasks for each scenario.
Cells are mean ± standard deviation over the 10 scenarios.

### Finishing time (lower is better)

| allocator | 3 robots | 4 robots | 5 robots | 6 robots | 7 robots | 8 robots |
|---|---|---|---|---|---|---|
| round-robin | 82.1 ± 7.8 | 64.3 ± 6.1 | 52.4 ± 8.7 | 49.8 ± 5.2 | 43.4 ± 5.9 | 42.1 ± 4.8 |
| greedy-nearest | 76.3 ± 9.2 | 65.0 ± 14.3 | 55.4 ± 13.4 | 51.4 ± 9.2 | 49.2 ± 9.8 | 40.9 ± 9.0 |
| ssi-minisum | 86.3 ± 20.8 | 67.7 ± 14.3 | 56.7 ± 12.9 | 53.7 ± 12.5 | 50.8 ± 11.8 | 46.5 ± 10.7 |
| ssi-minimax | **61.5 ± 6.4** | **46.5 ± 5.3** | **38.1 ± 3.4** | **32.8 ± 3.9** | **29.3 ± 3.6** | **26.7 ± 3.3** |

### Total distance (lower is better)

| allocator | 3 robots | 4 robots | 5 robots | 6 robots | 7 robots | 8 robots |
|---|---|---|---|---|---|---|
| round-robin | 214.1 ± 19.8 | 220.1 ± 19.4 | 215.1 ± 21.9 | 217.8 ± 22.8 | 214.5 ± 15.8 | 220.9 ± 18.3 |
| greedy-nearest | 172.8 ± 20.4 | 166.3 ± 19.1 | 158.4 ± 20.8 | 154.5 ± 19.6 | 149.5 ± 18.3 | 145.1 ± 18.2 |
| ssi-minisum | **154.9 ± 20.4** | **151.6 ± 20.8** | **147.8 ± 19.7** | **145.5 ± 19.2** | **142.5 ± 18.6** | **139.2 ± 16.3** |
| ssi-minimax | 164.4 ± 18.1 | 160.9 ± 17.6 | 155.9 ± 17.1 | 154.9 ± 18.7 | 153.7 ± 17.3 | 149.9 ± 16.4 |

### Findings

- **The bidding rule decides the objective.** MiniMax bidding finishes 29% sooner than
  MiniSum with 3 robots and 43% sooner with 8, for 6–8% more total distance.
- **Both auction wins hold scenario by scenario**, not only on average. Most of the ±
  spread comes from some scenarios being harder for every allocator, so the fair test is
  per scenario: MiniMax has the lowest or tied-lowest finishing time in 56 of 60
  scenarios, and MiniSum drives less than greedy in 56 of 60 (2 ties) and less than
  MiniMax in 58 of 60.
- **MiniSum concentrates work.** It has the lowest total distance but often the worst
  finishing time, because the robot already working in the busy area keeps winning cheap
  marginal bids.
- **Round-robin's distance does not improve with fleet size** (about 215–220 throughout),
  because it never uses positions. Every position-aware allocator drives less as the fleet grows.

## Run it

Python 3.10+.

```bash
git clone https://github.com/Mohammad-Abdrabbu/fleet-allocation.git
cd fleet-allocation
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python -m pytest -q                  # 47 tests
python -m scripts.compare            # one scenario, all four allocators
python -m scripts.run_experiments    # the full sweep → results/results.csv (240 runs)
python -m scripts.make_table         # the tables above → results/results.md
```

Run commands from the repository root with `python -m`, so that the `fleet` package
can be imported. If a ROS 2 environment is sourced in your shell, its `PYTHONPATH` can
interfere with pytest; prefix the command with `PYTHONPATH=""`.

## Layout

```
fleet/
  grid.py         4-connected grid, walls, move costs
  astar.py        A* with a pluggable heuristic (Manhattan by default)
  world.py        discrete-time simulator: robots, queues, pickup-and-delivery tasks
  allocators.py   round-robin, greedy-nearest, SSI auction (minisum / minimax)
  experiment.py   scenarios, single runs, sweeps, CSV output
  report.py       mean ± std summaries and Markdown tables
scripts/          compare, run_experiments, make_table
maps/             warehouse.txt
results/          results.csv (raw, one row per run), results.md (summary)
tests/            one test file per module
```

## Simulation model and its limits

- One tick = one move to a neighbouring cell; every move costs 1.
- A task's route is A* to the pickup followed by A* to the drop. Picking up and dropping off take no time.
- All tasks are known before execution starts (offline allocation); tasks are appended to the end of a robot's queue.
- **Robots do not block each other:** two robots may occupy the same cell.

The last point is the main simplification, and the subject of the next steps.

## Next steps

1. **Execution failures:** robots break down mid-task and their unfinished work is re-auctioned; completion rate with and without re-auctioning.
2. **Tasks arriving during execution** (online allocation).
3. **Congestion-aware bidding:** let robots block each other, then make bids account for the paths of other robots, coupling task allocation with multi-robot path planning. Standard bids treat each robot's cost as independent of the rest of the fleet; in narrow aisles that assumption breaks.

## References

- B. P. Gerkey and M. J. Matarić, "A formal analysis and taxonomy of task allocation in multi-robot systems," *International Journal of Robotics Research*, 2004.
- M. G. Lagoudakis et al., "Auction-based multi-robot routing," *Robotics: Science and Systems*, 2005.
- P. E. Hart, N. J. Nilsson and B. Raphael, "A formal basis for the heuristic determination of minimum cost paths," *IEEE Transactions on Systems Science and Cybernetics*, 1968.