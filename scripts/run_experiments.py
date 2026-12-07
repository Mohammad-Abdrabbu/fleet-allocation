from fleet.allocators import GreedyNearest, RoundRobin, SequentialAuction
from fleet.experiment import run_sweep, write_csv
from fleet.world import load_grid

grid = load_grid("maps/warehouse.txt")
allocators = [RoundRobin(), GreedyNearest(), SequentialAuction("minisum"), SequentialAuction("minimax")]

rows = run_sweep(grid, allocators, robot_counts=range(3, 9), seeds=range(10), n_tasks=20)
write_csv(rows, "results/results.csv")
print(f"wrote {len(rows)} runs to results/results.csv")