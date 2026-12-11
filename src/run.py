import sys
import gc
import time

import graphs
import scaling_fulkerson
import ford_fulkerson
import preflow_push


def run_algs(graph):
    """
    Run all of the max flow algorithms on the given [graph],
    using every graph backend.
    """
    backends = [
        ("list",   graphs.AdjacencyList),
        ("matrix", graphs.AdjacencyMatrix),
    ]

    algs = [
        ("scaling fulkerson", scaling_fulkerson.find_max_flow),
        ("ford fulkerson", ford_fulkerson.find_max_flow),
        ("preflow-push", preflow_push.find_max_flow),
    ]

    flows = set()
    for backend_name, backend in backends:
        for solver_name, solver in algs:
            # copy graph so we can override flows
            graph_copy = graphs.copy_graph(graph, backend)

            # diable GC to maybe make it more reliable
            gc.disable()
            start = time.thread_time_ns()
            max_flow = solver(graph_copy)
            end = time.thread_time_ns()
            gc.enable()

            runtime = (end - start) / 1000_000

            flows.add(max_flow)

            print(f"{backend_name:>10} -> {solver_name:>18} -> max flow: {max_flow} runtime: {runtime:.4f} ms")

    if len(flows) != 1:
        print("BUG FOUND: Divergent max flows")
        return False

    return True


if __name__ == '__main__':
    # Run the solver on every input file, for every backend.
    args = sys.argv[1:]
    if len(args) == 0:
        print("You need at least 1 CLI Arg! Enter the test file name!")
        sys.exit(1)

    all_passed = True
    for file in args:
        print()
        print("=== Running file", file)

        with open(file, "r") as file:
            file_content = file.read()
            graph = graphs.import_graph(file_content)

        passed = run_algs(graph)
        all_passed = all_passed and passed

    if not all_passed:
        print("BUGS FOUND ABOVE!")
        exit(1)




