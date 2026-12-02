from fleet.grid import Grid
from fleet.world import Robot, Task, World, load_grid, random_tasks

CORRIDOR = ["..........."]          # one row, columns 0..10


def test_load_grid(tmp_path):
    # tmp_path: pytest hands every test its own throwaway folder
    f = tmp_path / "tiny.txt"
    f.write_text("...\n.#.\n\n")
    g = load_grid(f)
    assert g.height == 2 and g.width == 3
    assert not g.passable((1, 1))


def test_one_step_moves_one_cell():
    w = World(Grid(CORRIDOR), [Robot(0, (0, 0))])
    w.assign(0, Task(0, (0, 2), (0, 4)))
    w.step()
    assert w.robots[0].pos == (0, 1) and w.time == 1


def test_single_task_finishes_at_route_length():
    w = World(Grid(CORRIDOR), [Robot(0, (0, 0))])
    w.assign(0, Task(0, (0, 2), (0, 4)))
    assert w.run() == 4                                   # 0 → 2 → 4
    assert w.robots[0].pos == (0, 4)
    assert w.completed == [(0, 0, 4)]


def test_pickup_at_own_cell_wastes_no_step():
    w = World(Grid(["...."]), [Robot(0, (0, 0))])
    w.assign(0, Task(0, (0, 0), (0, 3)))
    assert w.run() == 3


def test_taxonomy_section2_allocation():
    # Taxonomy §2: A at 0 does t1 then t3, B at 10 does t2 → A 4 + 5 = 9, B 5, total 14, finish 9
    t1, t2, t3 = Task(1, (0, 2), (0, 4)), Task(2, (0, 7), (0, 9)), Task(3, (0, 5), (0, 1))
    w = World(Grid(CORRIDOR), [Robot(0, (0, 0)), Robot(1, (0, 10))])
    w.assign(0, t1); w.assign(0, t3); w.assign(1, t2)
    assert w.run() == 9
    assert w.total_distance() == 14
    assert sorted(w.completed, key=lambda e: e[2]) == [(1, 0, 4), (2, 1, 5), (3, 0, 9)]


def test_taxonomy_section2_order_matters():
    # same robot, same two tasks, other order: 9 + 3 = 12
    w = World(Grid(CORRIDOR), [Robot(0, (0, 0))])
    w.assign(0, Task(3, (0, 5), (0, 1))); w.assign(0, Task(1, (0, 2), (0, 4)))
    assert w.run() == 12


def test_wall_detour_route():
    # grid search §1 grid: 2 moves to the pickup, then the 4-move detour round the wall
    w = World(Grid(["...", "##.", "..."]), [Robot(0, (0, 0))])
    w.assign(0, Task(0, (0, 2), (2, 0)))
    assert w.run() == 6


def test_no_tasks_finishes_at_zero():
    w = World(Grid(CORRIDOR), [Robot(0, (0, 0))])
    assert w.run() == 0


def test_render():
    w = World(Grid(["..#", "..."]), [Robot(0, (0, 0)), Robot(1, (1, 2))])
    assert w.render() == "0.#\n..1"
    w.robots[1].pos = (0, 0)
    assert w.render() == "*.#\n..."


def test_random_tasks_reproducible_and_valid():
    g = Grid(["....", ".#..", "...."])
    a = random_tasks(g, 5, seed=42)
    assert a == random_tasks(g, 5, seed=42)
    assert a != random_tasks(g, 5, seed=7)
    for t in a:
        assert t.pickup != t.drop
        assert g.passable(t.pickup) and g.passable(t.drop)
    assert [t.id for t in a] == [0, 1, 2, 3, 4]