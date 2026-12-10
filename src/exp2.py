import copy
import time
import statistics
import gc

import graphs
import ford_fulkerson
import scaling_fulkerson
import preflow_push

size_options = [16, 32, 64, 128]

graph_generators = \
[ # Random
    (f"random {n}x{p}", lambda : graphs.generate_random(n, p, min_weight = 1, max_weight = 1000))
    for p in [0.1, 0.25, 0.5, 0.75]
    for n in size_options
] + [ # Mesh
    (f"mesh {n}", lambda : graphs.generate_mesh(n))
    for n in size_options
] + [ # generate_bipartite
    (f"bipartite {x}x{y}", lambda : graphs.generate_bipartite(n, p, min_weight = 1, max_weight = 1000))
    for x in size_options
    for y in size_options
]

graph_solvers =\
[
    ("ford-fulkerson BFS", lambda graph :
        ford_fulkerson.find_max_flow(graph, path_finder=ford_fulkerson.BFS)),
    ("ford-fulkerson DFS", lambda graph :
        ford_fulkerson.find_max_flow(graph, path_finder=ford_fulkerson.DFS)),

    ("scaling ford-fulkerson BFS", lambda graph :
        scaling_fulkerson.find_max_flow(graph, search_function=ford_fulkerson.BFS)),
    ("scaling ford-fulkerson DFS", lambda graph :
        scaling_fulkerson.find_max_flow(graph, search_function=ford_fulkerson.DFS)),

    ("preflow-push", lambda graph : preflow_push.find_max_flow(graph))
]

run_count = 10

print(f"Running {len(graph_solvers)} over {len(graph_generators)} graphs {run_count} times")

for (generator_name, generator) in graph_generators:
    graph = generator()

    print(f"{generator_name}:")

    expected_max_flow = ford_fulkerson.find_max_flow(copy.deepcopy(graph))

    for (solver_name, solver) in graph_solvers:
        runtimes = []

        for run in range(run_count):
            graph_copy = copy.deepcopy(graph)

            gc.disable()
            start = time.process_time_ns()
            max_flow = solver(graph_copy)
            end = time.process_time_ns()
            gc.enable()
            runtime = (end - start) / 1000_000

            runtimes.append(runtime)
            assert max_flow == expected_max_flow

        average = sum(runtimes) / len(runtimes)
        stdev = statistics.stdev(runtimes)

        print(f"\t{solver_name} took avg: {average:.4f}ms stdev: {stdev:.4f}")
        print("\t", runtimes)

