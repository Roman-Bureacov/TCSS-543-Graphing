from pathlib import Path
from time import perf_counter

from model.graph import Graphh
from controller.ScalingFulkerson import ScalingFulkerson


def main():

    data_dir = Path("../data/samples")

    for filename in sorted(data_dir.rglob("*.txt")):

        # Exclude documentation and output files.
        if filename.name.lower().replace(" ", "") in (
            "readme.txt", "output.txt"
        ):
            continue

        # Load a fresh graph.
        graph = Graphh()
        graph.import_from_file(str(filename))

        algorithm = ScalingFulkerson(graph)

        # Run algorithm and measure execution time.
        start = perf_counter()
        max_flow = algorithm.max_flow()
        runtime = (perf_counter() - start) * 1000

        # Print graph information.
        print("\n" + "=" * 50)
        print(f"Graph type: {filename.parent.name}")
        print(f"Filename: {filename.name}")
        print(f"Vertices: {len(graph.adj)}")
        print(f"Edges: {sum(1 for u in graph.adj for e in graph.adj[u] if e.u == u)}")

        # Print algorithm metrics.
        print(f"Maximum flow: {max_flow}")
        print(f"Execution time: {runtime:.4f} ms")
        print(f"Edge examinations: {algorithm.metrics.edge_examinations}")
        print(f"Augmentations: {algorithm.metrics.augmentations}")
        print(f"Path searches: {algorithm.metrics.path_searches}")


if __name__ == "__main__":
    main()