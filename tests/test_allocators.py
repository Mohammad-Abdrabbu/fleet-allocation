from fleet.allocators import Allocator, GreedyNearest, RoundRobin, path_cost
from fleet.grid import Grid
from fleet.world import Robot, Task, World, load_grid, random_tasks

CORRIDOR = ["..........."]          # one row, columns 0..10


def ids(queue):
    return [t.id for t in queue]


# ---- helpers --------------------------------------------------------------

def test_end_pos():
    r = Robot(0, (0, 0))
    assert r.end_pos() == (0, 0)                              # idle: where it stands
    r.queue = [Task(0, (0, 2), (0, 4)), Task(1, (0, 5), (0, 7))]
    assert r.end_pos() == (0, 7)                              # last queued drop
    r.queue = []
    r.task = Task(2, (0, 1), (0, 3))
    assert r.end_pos() == (0, 3)                              # current task's drop


def test_path_cost():
    g = Grid(["...", "##.", "..."])
    assert path_cost(g, (0, 0), (2, 0)) == 6                  # the wall detour
    assert path_cost(Grid([".#."]), (0, 0), (0, 2)) == float("inf")


# ---- round-robin ------------------------------------------------------------

def test_round_robin_cycles_through_robots():
    w = World(Grid(CORRIDOR), [Robot(0, (0, 0)), Robot(1, (0, 5)), Robot(2, (0, 10))])
    tasks = [Task(i, (0, i), (0, i + 1)) for i in range(5)]
    RoundRobin().allocate(w, tasks)
    assert [ids(r.queue) for r in w.robots] == [[0, 3], [1, 4], [2]]


# ---- greedy-nearest ---------------------------------------------------------

def test_greedy_picks_nearest_robot():
    w = World(Grid(CORRIDOR), [Robot(0, (0, 0)), Robot(1, (0, 10))])
    GreedyNearest().allocate(w, [Task(0, (0, 8), (0, 9))])    # A: 8 away, B: 2 away
    assert ids(w.robots[1].queue) == [0]


def test_greedy_measures_from_end_of_queue():
    # t0 → B (1 vs 9). B will then be at (0,1), so for t1 B is 1 away and A is 2 away → B again.
    # Measured from B's CURRENT position (0,10), t1 would wrongly go to A.
    w = World(Grid(CORRIDOR), [Robot(0, (0, 0)), Robot(1, (0, 10))])
    t0, t1 = Task(0, (0, 9), (0, 1)), Task(1, (0, 2), (0, 3))
    GreedyNearest().allocate(w, [t0, t1])
    assert ids(w.robots[0].queue) == [] and ids(w.robots[1].queue) == [0, 1]


def test_greedy_tie_goes_to_lowest_id():
    w = World(Grid(CORRIDOR), [Robot(0, (0, 0)), Robot(1, (0, 4))])
    GreedyNearest().allocate(w, [Task(0, (0, 2), (0, 3))])    # both 2 away
    assert ids(w.robots[0].queue) == [0]


def test_greedy_uses_real_paths_not_manhattan():
    # A at (0,0): Manhattan to (2,0) is 2, but the wall makes the real path 6.
    # B at (2,2): 2 away for real. Manhattan would call it a tie and pick A.
    g = Grid(["...", "##.", "..."])
    w = World(g, [Robot(0, (0, 0)), Robot(1, (2, 2))])
    GreedyNearest().allocate(w, [Task(0, (2, 0), (2, 1))])
    assert ids(w.robots[1].queue) == [0]


# ---- both: the shared interface --------------------------------------------

def test_both_are_allocators_with_names():
    for a in (RoundRobin(), GreedyNearest()):
        assert isinstance(a, Allocator)
    assert RoundRobin().name == "round-robin" and GreedyNearest().name == "greedy-nearest"


def test_both_complete_every_task_on_the_warehouse():
    grid = load_grid("maps/warehouse.txt")
    tasks = random_tasks(grid, 10, seed=1)
    for allocator in (RoundRobin(), GreedyNearest()):
        w = World(grid, [Robot(0, (0, 0)), Robot(1, (4, 9)), Robot(2, (2, 5))])
        allocator.allocate(w, tasks)
        w.run()
        assert len(w.completed) == 10