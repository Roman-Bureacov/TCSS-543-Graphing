from pathlib import Path
import sys
from time import perf_counter

SRC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SRC))

import graphs
import scaling_fulkerson
# import ford_fulkerson

DATA = (
    SRC.parent
    / "data"
    / "samples"
    / "Ford-Fulkerson-Worst-Case-Graphs"
)


def main():

    algorithms = [
        # ("FF", ford_fulkerson.find_max_flow),
        ("SFF", scaling_fulkerson.find_max_flow),
    ]

    for r in (3, 10, 50, 100, 250, 500, 1000):

        path = DATA / f"short_paths_{r}.txt"
        content = path.read_text()

        print(f"\nr={r}, n={r+5}, m={2*r+4}")

        for name, find_max_flow in algorithms:

            # Import fresh graph
            graph = graphs.import_graph(
                content,
                graph_class=graphs.AdjacencyList
            )

            # Reset metrics
            graph.metrics = graphs.Metrics()

            # Run algorithm
            start = perf_counter()

            flow = find_max_flow(
                graph,
                graph.source,
                graph.sink,
                search_function=scaling_fulkerson.bfs
            )

            elapsed = (perf_counter() - start) * 1000

            # Print metrics
            print(f"{name}:")
            print(f"  Maximum flow: {flow}")
            print(f"  Edge examinations: {graph.metrics.edge_examinations}")
            print(f"  Edge Lookups: {graph.metrics.edge_lookups}")
            print(f"  Augmentations: {graph.metrics.successful_path_searches}")
            print(f"  Path attempts: {graph.metrics.path_searches}")
            print(f"  Time: {elapsed:.6f} ms")


if __name__ == "__main__":
    main()