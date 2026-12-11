import copy
import time
import statistics
import gc

import graphs
import ford_fulkerson
import scaling_fulkerson
import preflow_push

"""
  Experiment script for the max flow algoritms

  Generates a number of flow networks (ramdom, mesh and bipartite), runs the algorithms on each graph several times,
  checks that every algorithm returns the same max flow.
  prints the average runtime, and standard deviation of each algorithm
"""

# The values used for the size of the graphs, number of nodes or side length for mesh
size_options = [16, 32, 64, 128]

# each of the following is -> (name, generator) wher the generator is a function tjat returns a new Graph
# Generators are stored as lambdas so graph is only built in the main loop
graph_generators = \
[ # Random: Every combination of edge probability p and node count n, weightd are random in range(1, 1000)
    (f"random {n}x{p}", lambda : graphs.generate_random(n, p, min_weight = 1, max_weight = 1000))
    for p in [0.1, 0.25, 0.5, 0.75]
    for n in size_options
] + [ # Mesh : Mesh graph for each size n
    (f"mesh {n}", lambda : graphs.generate_mesh(n))
    for n in size_options
] + [ # generate_bipartite: Uses x amd y instead of n and p,
    # Every graph combination of left side x and right side y
    (f"bipartite {x}x{y}", lambda : graphs.generate_bipartite(x, y))
    for x in size_options
    for y in size_options
]

# each of the following is (name, solver) -> the solver is a function that takes a graph and returns its max flow
# every solver is run on a copy of the graph as they modify the flow
graph_solvers =\
[
    # both version of the ford-fulkerson algorith with BFS and DFS
    ("ford-fulkerson BFS", lambda graph :
        ford_fulkerson.find_max_flow(graph, path_finder=ford_fulkerson.BFS)),
    ("ford-fulkerson DFS", lambda graph :
        ford_fulkerson.find_max_flow(graph, path_finder=ford_fulkerson.DFS)),

    # both version of the Scaling ford-fulkerson algorith with BFS and DFS (BFS and DFS implemented in ford_fulkerson)
    ("scaling ford-fulkerson BFS", lambda graph :
        scaling_fulkerson.find_max_flow(graph, search_function=ford_fulkerson.BFS)),
    ("scaling ford-fulkerson DFS", lambda graph :
        scaling_fulkerson.find_max_flow(graph, search_function=ford_fulkerson.DFS)),

    # Preflow-push algorithm (does not need BFS or DFS -> does not use augmenting path)
    ("preflow-push", lambda graph : preflow_push.find_max_flow(graph))
]
# Number of times each solver is run on each graph
run_count = 10

print(f"Running {len(graph_solvers)} over {len(graph_generators)} graphs {run_count} times")
    
for (generator_name, generator) in graph_generators:
    # Builds the graph once, every solver runs on a copy of the same graph
    graph = generator()

    print(f"{generator_name}:")

    #Store the expected answer found using ford fulkerson 
    expected_max_flow = ford_fulkerson.find_max_flow(copy.deepcopy(graph))
    
    for (solver_name, solver) in graph_solvers:
        #runtime of each algorithm in milliseconds
        runtimes = []

        for run in range(run_count):
            # Fresh copy of each run -> ensure that no flow remains from previous run
            graph_copy = copy.deepcopy(graph)

            # Turn off garbage collector while timing so it can't pause mid-run
            # process_time_ns measures CPU time of the process, ignoring time spent waiting/sleeping 
            gc.disable()
            start = time.process_time_ns()
            max_flow = solver(graph_copy)
            end = time.process_time_ns()
            gc.enable()
            runtime = (end - start) / 1000_000

            runtimes.append(runtime)
            assert max_flow == expected_max_flow

        average = sum(runtimes) / len(runtimes)
        # Sample standard deviation, shows how consistent algorithms were
        stdev = statistics.stdev(runtimes)

        print(f"\t{solver_name} took avg: {average:.4f}ms stdev: {stdev:.4f}")
        # prints the raw runtimes of every run as well
        print("\t", runtimes)

