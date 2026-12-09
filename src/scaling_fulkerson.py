from collections import deque
from collections.abc import Callable
from graphs import Graph, Node, Edge, ResidualEdge, AdjacencyList, generate_random
from time import perf_counter
from ford_fulkerson import DFS, BFS, reverse_path, find_bottleneck
AugmentingPath = list[tuple[Node, Node, bool]]
SearchFunction = Callable[[Graph, Node, Node, int], AugmentingPath | None]


# ==============================
# Find Maximum Capacity
# ==============================

def find_max_capacity(graph) -> int:
    max_capacity = 0
    
    for u in graph.nodes():
        for v in graph[u, Node]:
            edge = graph[u, v]
            if isinstance(edge, ResidualEdge):
                continue
            max_capacity = max(
                max_capacity,
                edge.capacity()
            )

    return max_capacity

# ==============================
# Scaling Ford-Fulkerson
# ==============================

def find_max_flow(
    graph: Graph,
    source: Node | None = None,
    sink: Node | None = None,
    search_function: SearchFunction = DFS,
) -> int:
    """Compute maximum flow using capacity scaling.

    Args:
        graph: Network flow graph, initially with zero flow.
        source: Source node; defaults to graph.source.
        sink: Sink node; defaults to graph.sink.
        search_function: DFS or BFS to find augmenting paths.

    Returns:
        Maximum flow value.
    """
    if not source: source = graph.source
    if not sink: sink = graph.sink

    if source == sink:
        return 0

    C = find_max_capacity(graph)
    if C == 0:
        return 0
    
    graph.add_residual_edges()

    delta = 1
    while delta * 2 <= C:
        delta *= 2

    max_flow = 0
    while delta >= 1:
        while True:
            parent = search_function(
                graph, source, sink, delta
            )
            if parent is None:
                break
            path = reverse_path(parent, source, sink)
            bottleneck = find_bottleneck(graph, path)
            for u, v in path:
                graph[u,v].add_flow(bottleneck)
            max_flow += bottleneck

        delta //= 2

    return max_flow

# def main():

    # search_functions = [
    #     ("BFS", bfs),
    #     ("DFS", dfs),
    # ]

    # for name, search_function in search_functions:

    #     print(f"\n{'=' * 40}")
    #     print(f"Scaling Ford-Fulkerson ({name})")
    #     print(f"{'=' * 40}")

    #     # Create nodes
    #     source = Node("s")
    #     sink = Node("t")
    #     a = Node("A")
    #     b = Node("B")

    #     # Initialize a fresh graph
    #     graph: Graph = AdjacencyList({source, sink, a, b})

    #     # Add directed edges
    #     graph[source, a] = Edge(capacity=10, flow=0)
    #     graph[source, b] = Edge(capacity=8, flow=0)
    #     graph[a, b] = Edge(capacity=3, flow=0)
    #     graph[a, sink] = Edge(capacity=7, flow=0)
    #     graph[b, sink] = Edge(capacity=10, flow=0)



    #     # Run Scaling Ford-Fulkerson
    #     start = perf_counter()

    #     max_flow = find_max_flow(
    #         graph,
    #         source,
    #         sink,
    #         search_function=search_function
    #     )

    #     elapsed = (perf_counter() - start) * 1000

    #     # Save algorithm metrics before verification
    #     edge_examinations = graph.metrics.edge_examinations
    #     edge_lookups = graph.metrics.edge_lookups
    #     augmentations = graph.metrics.successful_path_searches
    #     path_attempts = graph.metrics.path_searches

    #     print(f"Maximum flow: {max_flow}")

    #     # Print final flow on each original edge
    #     for u in graph.nodes():
    #         for v in graph[u, Node]:
    #             edge = graph[u, v]

    #             print(f"{u} -> {v}: {edge.flow}/{edge.capacity}")

    #     # Verify maximum flow
    #     expected_flow = 17

    #     assert max_flow == expected_flow, (
    #         f"Expected {expected_flow}, got {max_flow}"
    #     )

    #     # Verify edge capacity constraints
    #     for u in graph.nodes():
    #         for v in graph[u, Node]:
    #             edge = graph[u, v]

    #             assert 0 <= edge.flow <= edge.capacity, (
    #                 f"Invalid flow on edge {u} -> {v}"
    #             )

    #     # Verify flow conservation
    #     for u in graph.nodes():

    #         if u == source or u == sink:
    #             continue

    #         incoming_flow = sum(
    #             graph[v, u].flow
    #             for v in graph[Node, u]
    #         )

    #         outgoing_flow = sum(
    #             graph[u, v].flow
    #             for v in graph[u, Node]
    #         )

    #         assert incoming_flow == outgoing_flow, (
    #             f"Flow conservation violated at {u}"
    #         )

    #     # Verify source net flow
    #     source_flow = sum(
    #         graph[source, v].flow
    #         for v in graph[source, Node]
    #     ) - sum(
    #         graph[v, source].flow
    #         for v in graph[Node, source]
    #     )

    #     # Verify sink net flow
    #     sink_flow = sum(
    #         graph[v, sink].flow
    #         for v in graph[Node, sink]
    #     ) - sum(
    #         graph[sink, v].flow
    #         for v in graph[sink, Node]
    #     )

    #     assert source_flow == max_flow
    #     assert sink_flow == max_flow

    #     # Print metrics
    #     print(f"\n{name}: All tests passed!")
    #     print(f"  Edge examinations: {edge_examinations}")
    #     print(f"  Edge lookups: {edge_lookups}")
    #     print(f"  Augmentations: {augmentations}")
    #     print(f"  Path attempts: {path_attempts}")
    #     print(f"  Execution time: {elapsed:.6f} ms")

    # print("\nBoth BFS and DFS passed all tests!")


if __name__ == "__main__":
    # main()
    G = generate_random(8, .3, 6, 8)
    print(G)
    print(find_max_flow(G))
