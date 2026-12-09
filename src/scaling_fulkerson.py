"""Capacity-scaling Ford-Fulkerson using the same residual graph and
path finders as ford_fulkerson.py. Requires an initially zero-flow graph.
"""
from graphs import Graph, Node, Edge, AdjacencyList
from ford_fulkerson import build_res_graph, BFS as bfs, DFS as dfs
from time import perf_counter


def find_max_flow(
    graph: Graph,
    source: Node | None = None,
    sink: Node | None = None,
    search_function=dfs,
) -> int:
    if source is None:
        source = graph.source
    if sink is None:
        sink = graph.sink
    if source is None or sink is None:
        raise ValueError("Missing source or sink")

    # Build the explicit residual graph only once.
    res_graph = build_res_graph(graph)
    if source not in res_graph or sink not in res_graph:
        raise ValueError("Source and sink must belong to the graph")
    if source == sink:
        return 0

    # Find C using the original Edge references already in the residual graph.
    C = max(
        (edge.capacity for entries in res_graph.values()
         for _, _, _, edge in entries if edge is not None),
        default=0,
    )
    if C == 0:
        return 0

    delta = 1
    while delta * 2 <= C:
        delta *= 2

    max_flow = 0
    path = {}
    metrics = graph.metrics

    while delta >= 1:
        while True:
            metrics.path_searches += 1
            found = search_function(
                res_graph, source, sink, path,
                delta=delta, metrics=metrics,
            )
            if not found:
                break
            metrics.successful_path_searches += 1

            # Trace the path backward to find its bottleneck.
            bottleneck = float("inf")
            v = sink
            while v != source:
                u, i = path[v]
                bottleneck = min(bottleneck, res_graph[u][i][1])
                v = u

            # Update the paired forward/reverse residual entries.
            v = sink
            while v != source:
                u, i = path[v]
                entry = res_graph[u][i]
                entry[1] -= bottleneck
                res_graph[v][entry[2]][1] += bottleneck
                metrics.edge_modifications += 1
                v = u

            max_flow += bottleneck

        delta //= 2

    # Synchronize original Edge.flow values once after all scaling phases.
    for entries in res_graph.values():
        for _, remainder, _, edge in entries:
            if edge is not None:
                edge.flow = edge.capacity - remainder

    return max_flow


def main():

    search_functions = [
        ("BFS", bfs),
        ("DFS", dfs),
    ]

    for name, search_function in search_functions:

        print(f"\n{'=' * 40}")
        print(f"Scaling Ford-Fulkerson ({name})")
        print(f"{'=' * 40}")

        # Create nodes
        source = Node("s")
        sink = Node("t")
        a = Node("A")
        b = Node("B")

        # Initialize a fresh graph
        graph: Graph = AdjacencyList({source, sink, a, b})

        # Add directed edges
        graph[source, a] = Edge(capacity=10, flow=0)
        graph[source, b] = Edge(capacity=8, flow=0)
        graph[a, b] = Edge(capacity=3, flow=0)
        graph[a, sink] = Edge(capacity=7, flow=0)
        graph[b, sink] = Edge(capacity=10, flow=0)



        # Run Scaling Ford-Fulkerson
        start = perf_counter()

        max_flow = find_max_flow(
            graph,
            source,
            sink,
            search_function=search_function
        )

        elapsed = (perf_counter() - start) * 1000

        # Save algorithm metrics before verification
        edge_examinations = graph.metrics.edge_examinations
        edge_lookups = graph.metrics.edge_lookups
        augmentations = graph.metrics.successful_path_searches
        path_attempts = graph.metrics.path_searches

        print(f"Maximum flow: {max_flow}")

        # Print final flow on each original edge
        for u in graph.nodes():
            for v in graph[u, Node]:
                edge = graph[u, v]

                print(f"{u} -> {v}: {edge.flow}/{edge.capacity}")

        # Verify maximum flow
        expected_flow = 17

        assert max_flow == expected_flow, (
            f"Expected {expected_flow}, got {max_flow}"
        )

        # Verify edge capacity constraints
        for u in graph.nodes():
            for v in graph[u, Node]:
                edge = graph[u, v]

                assert 0 <= edge.flow <= edge.capacity, (
                    f"Invalid flow on edge {u} -> {v}"
                )

        # Verify flow conservation
        for u in graph.nodes():

            if u == source or u == sink:
                continue

            incoming_flow = sum(
                graph[v, u].flow
                for v in graph[Node, u]
            )

            outgoing_flow = sum(
                graph[u, v].flow
                for v in graph[u, Node]
            )

            assert incoming_flow == outgoing_flow, (
                f"Flow conservation violated at {u}"
            )

        # Verify source net flow
        source_flow = sum(
            graph[source, v].flow
            for v in graph[source, Node]
        ) - sum(
            graph[v, source].flow
            for v in graph[Node, source]
        )

        # Verify sink net flow
        sink_flow = sum(
            graph[v, sink].flow
            for v in graph[Node, sink]
        ) - sum(
            graph[sink, v].flow
            for v in graph[sink, Node]
        )

        assert source_flow == max_flow
        assert sink_flow == max_flow

        # Print metrics
        print(f"\n{name}: All tests passed!")
        print(f"  Edge examinations: {edge_examinations}")
        print(f"  Edge lookups: {edge_lookups}")
        print(f"  Augmentations: {augmentations}")
        print(f"  Path attempts: {path_attempts}")
        print(f"  Execution time: {elapsed:.6f} ms")

    print("\nBoth BFS and DFS passed all tests!")


if __name__ == "__main__":
    main()
