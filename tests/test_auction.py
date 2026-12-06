import pytest

from fleet.allocators import Allocator, SequentialAuction, marginal_cost, route_length
from fleet.grid import Grid
from fleet.world import Robot, Task, World, load_grid, random_tasks

CORRIDOR = Grid(["..........."])          # one row, columns 0..10


def ids(queue):
    return [t.id for t in queue]


def two_robots():
    return World(CORRIDOR, [Robot(0, (0, 0)), Robot(1, (0, 10))])


# ---- the bid ingredients (§2, §4) ------------------------------------------

def test_marginal_cost_section2_example():
    a = Robot(0, (0, 0), queue=[Task(1, (0, 2), (0, 4))])      # A will end at 4
    b = Robot(1, (0, 10))
    t3 = Task(3, (0, 5), (0, 1))
    assert marginal_cost(CORRIDOR, a, t3) == 5                  # |4 − 5| + |5 − 1|
    assert marginal_cost(CORRIDOR, b, t3) == 9                  # |10 − 5| + |5 − 1|


def test_route_length():
    r = Robot(0, (0, 0))
    assert route_length(CORRIDOR, r) == 0
    r.queue = [Task(1, (0, 2), (0, 4))]
    assert route_length(CORRIDOR, r) == 4                       # 0 → 2 → 4
    r.queue.append(Task(3, (0, 5), (0, 1)))
    assert route_length(CORRIDOR, r) == 9                       # + 4 → 5 → 1


def test_bid_rules():
    a = Robot(0, (0, 0), queue=[Task(1, (0, 2), (0, 4))])
    t3 = Task(3, (0, 5), (0, 1))
    assert SequentialAuction("minisum").bid(CORRIDOR, a, t3) == 5        # marginal only
    assert SequentialAuction("minimax").bid(CORRIDOR, a, t3) == 4 + 5    # whole route with it


def test_names_and_bad_rule():
    assert isinstance(SequentialAuction(), Allocator)
    assert SequentialAuction("minisum").name == "ssi-minisum"
    assert SequentialAuction("minimax").name == "ssi-minimax"
    with pytest.raises(ValueError):
        SequentialAuction("fastest")


# ---- §3's worked example and Q3, as tests -----------------------------------

def test_section3_worked_example_minisum():
    # rounds: (A,t1) wins a 2–2 tie on task id · (B,t2) at 2 · (A,t0) wins a 6–6 tie on robot id
    w = two_robots()
    auction = SequentialAuction("minisum")
    auction.allocate(w, [Task(0, (0, 5), (0, 6)), Task(1, (0, 1), (0, 0)), Task(2, (0, 9), (0, 10))])
    assert [ids(r.queue) for r in w.robots] == [[1, 0], [2]]
    assert auction.winning_bids == [2, 2, 6]
    assert w.run() == 8 and w.total_distance() == 10


def test_q3_minisum_sends_everything_to_a():
    w = two_robots()
    auction = SequentialAuction("minisum")
    auction.allocate(w, [Task(0, (0, 6), (0, 4)), Task(1, (0, 3), (0, 2))])
    assert [ids(r.queue) for r in w.robots] == [[1, 0], []]
    assert auction.winning_bids == [4, 6]
    assert w.run() == 10 and w.total_distance() == 10


def test_q3_minimax_spreads_the_work():
    # §4: round 2, A bids 4 + 6 = 10 (its route counts against it), B bids 6 → B
    w = two_robots()
    auction = SequentialAuction("minimax")
    auction.allocate(w, [Task(0, (0, 6), (0, 4)), Task(1, (0, 3), (0, 2))])
    assert [ids(r.queue) for r in w.robots] == [[1], [0]]
    assert auction.winning_bids == [4, 6]
    assert w.run() == 6 and w.total_distance() == 10


# ---- on the warehouse --------------------------------------------------------

def warehouse_world():
    grid = load_grid("maps/warehouse.txt")
    return grid, World(grid, [Robot(0, (0, 0)), Robot(1, (4, 9)), Robot(2, (2, 5))])


def test_minisum_total_distance_equals_sum_of_winning_bids():
    # §2's identity, on a real map
    grid, w = warehouse_world()
    auction = SequentialAuction("minisum")
    auction.allocate(w, random_tasks(grid, 10, seed=1))
    w.run()
    assert w.total_distance() == sum(auction.winning_bids)


def test_both_rules_complete_every_task():
    for rule in ("minisum", "minimax"):
        grid, w = warehouse_world()
        SequentialAuction(rule).allocate(w, random_tasks(grid, 10, seed=1))
        w.run()
        assert len(w.completed) == 10