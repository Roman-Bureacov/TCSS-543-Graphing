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
    """Find the maximum flow using the Scaling Ford-Fulkerson algorithm.

    Uses BFS or DFS to find augmenting paths based on the scaling
    factor delta. Updates edge flows and collects performance metrics.
    Returns the total maximum flow from source to sink.
    """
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
    # Initialize delta to the largest power of 2 <= C
    delta = 1
    while delta * 2 <= C:
        delta *= 2

    max_flow = 0
    path = {}
    metrics = graph.metrics

    while delta >= 1:
        while True:
            metrics.path_searches += 1
            
            # Can use either BFS or DFS.
            # Only consider edges with residual capacity >= delta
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
                entry[1] -= bottleneck # Decrease the forward residual capacity
                res_graph[v][entry[2]][1] += bottleneck # Increase the reverse residual capacity
                metrics.edge_modifications += 1
                v = u
            # Add the bottleneck to the total flow
            max_flow += bottleneck

        delta //= 2 #Reduce delta to allow smaller capacity edges

    # Synchronize original Edge.flow values once after all scaling phases.
    for entries in res_graph.values():
        for _, remainder, _, edge in entries:
            if edge is not None:
                edge.flow = edge.capacity - remainder

    return max_flow


def main():
    print(f"scaling_fulkerson.py")


if __name__ == "__main__":
    main()
