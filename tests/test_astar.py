from fleet.astar import astar, manhattan
from fleet.grid import Grid


def assert_valid_path(grid, path, start, goal):
    """Path starts and ends right, every step is one 4-connected move onto a free cell."""
    assert path[0] == start and path[-1] == goal
    for a, b in zip(path, path[1:]):
        assert manhattan(a, b) == 1, f"illegal step {a} -> {b}"
        assert grid.passable(b), f"steps into a wall at {b}"


# ---- grid -------------------------------------------------------------

def test_neighbors_corner_and_wall():
    g = Grid(["...", "##.", "..."])
    assert g.neighbors((0, 0)) == [(0, 1)]                # up/left out of bounds, down is a wall
    assert g.neighbors((1, 2)) == [(0, 2), (2, 2)]        # left is a wall, right out of bounds


def test_cost_default_and_custom():
    g = Grid(["..."], costs={(0, 1): 10})
    assert g.cost((0, 0)) == 1 and g.cost((0, 1)) == 10


# ---- heuristic --------------------------------------------------------

def test_manhattan():
    assert manhattan((0, 0), (2, 3)) == 5
    assert manhattan((2, 3), (0, 0)) == 5


# ---- A*: the four the gate names --------------------------------------

def test_open_grid():
    # §2 hand count: 2 down + 2 right = 4 moves
    g = Grid(["...", "...", "..."])
    path, cost = astar(g, (0, 0), (2, 2))
    assert cost == 4 and len(path) == 5
    assert_valid_path(g, path, (0, 0), (2, 2))


def test_wall_detour():
    # §1's walled grid: the only way down is column 2 → right 2, down 2, left 2 = 6
    g = Grid(["...", "##.", "..."])
    path, cost = astar(g, (0, 0), (2, 0))
    assert cost == 6
    assert path == [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2), (2, 1), (2, 0)]


def test_unreachable():
    g = Grid([".#.", ".#.", ".#."])
    assert astar(g, (0, 0), (0, 2)) is None


def test_start_equals_goal():
    g = Grid(["..."])
    assert astar(g, (0, 1), (0, 1)) == ([(0, 1)], 0)


# ---- A*: Friday's §3 and §6 lessons, as tests -------------------------

def test_expensive_cell_detour():
    # §3: straight through M costs 10 + 1 = 11; the bottom detour costs 4
    g = Grid(["...", "..."], costs={(0, 1): 10})
    path, cost = astar(g, (0, 0), (0, 2))
    assert cost == 4
    assert path == [(0, 0), (1, 0), (1, 1), (1, 2), (0, 2)]


def test_overestimating_heuristic_loses_optimality():
    # §6: with h = 5 × Manhattan, A* takes M first and returns the 11-cost route
    g = Grid(["...", "..."], costs={(0, 1): 10})
    path, cost = astar(g, (0, 0), (0, 2), heuristic=lambda a, b: 5 * manhattan(a, b))
    assert cost == 11
    assert path == [(0, 0), (0, 1), (0, 2)]