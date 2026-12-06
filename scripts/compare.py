from fleet.allocators import GreedyNearest, RoundRobin, SequentialAuction
from fleet.world import Robot, World, load_grid, random_tasks

grid = load_grid("maps/warehouse.txt")
tasks = random_tasks(grid, 10, seed=1)

for allocator in [RoundRobin(), GreedyNearest(), SequentialAuction("minisum"), SequentialAuction("minimax")]:
    world = World(grid, [Robot(0, (0, 0)), Robot(1, (4, 9)), Robot(2, (2, 5))])
    allocator.allocate(world, tasks)
    finish = world.run()
    print(f"{allocator.name:15}  finish {finish:3}   distance {world.total_distance():5.0f}   "
          f"completed {len(world.completed)}/{len(tasks)}")