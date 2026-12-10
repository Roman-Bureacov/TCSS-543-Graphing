from collections import deque
from graphs import Graph, Node, AdjacencyList, Edge, Metrics


# ==============================
# Preflow-Push (FIFO)
# ==============================

def find_max_flow(
    graph: Graph,
    source: Node | None = None,
    sink: Node | None = None,
) -> int:
    """
    Compute maximum flow using FIFO preflow-push.

    The input graph must initially have zero flow and nonnegative capacities.
    Updates the original edges in place and returns the maximum flow value.
    Works with both AdjacencyList and AdjacencyMatrix.
    """
    if source is None:
        source = graph.source
    if sink is None:
        sink = graph.sink
    if source == sink:
        return 0

    nodes = graph.nodes()
    if source not in nodes or sink not in nodes:
        raise ValueError("Source and sink must belong to the graph")

    height = {u: 0 for u in nodes}
    excess = {u: 0 for u in nodes}
    height[source] = len(nodes)

    # Cache incident edge directions, not residual capacities.
    # An antiparallel edge is distinct from a backward residual edge.
    neighbors = {
        u: [(v, True) for v in graph[u, Node] if v != u]
        + [(v, False) for v in graph[Node, u] if v != u]
        for u in nodes
    }
    current = {u: 0 for u in nodes}
    active = deque()

    def activate(u: Node) -> None:
        if u != source and u != sink:
            active.append(u)

    def residual_capacity(u: Node, v: Node, forward: bool) -> int:
        graph.metrics.edge_examinations += 1
        if forward:
            edge = graph[u, v]
            return edge.capacity - edge.flow
        edge = graph[v, u]
        return edge.flow

    def push(u: Node, v: Node, forward: bool, amount: int) -> None:
        if forward:
            graph[u, v].flow += amount
        else:
            graph[v, u].flow -= amount

        graph.metrics.edge_modifications += 1
        was_inactive = excess[v] == 0
        excess[u] -= amount
        excess[v] += amount
        if was_inactive and excess[v] > 0:
            activate(v)

    for v, forward in neighbors[source]:
        if forward:
            capacity = residual_capacity(source, v, True)
            if capacity > 0:
                push(source, v, True, capacity)

    def relabel(u: Node) -> None:
        min_height = min(
            (height[v] for v, forward in neighbors[u]
             if residual_capacity(u, v, forward) > 0),
            default=None,
        )
        if min_height is None:
            raise RuntimeError("Active node has no residual neighbor")
        height[u] = min_height + 1
        current[u] = 0

    while active:
        u = active.popleft()

        while excess[u] > 0:
            if current[u] == len(neighbors[u]):
                relabel(u)
                continue

            v, forward = neighbors[u][current[u]]
            residual = residual_capacity(u, v, forward)

            if residual > 0 and height[u] == height[v] + 1:
                amount = min(excess[u], residual)
                push(u, v, forward, amount)
            else:
                current[u] += 1

    return excess[sink]


def main():
    import graphs
    graph = graphs.generate_bipartite(10, 10, 1, 3)
    # graph = graphs.generate_random(8, .7, 1, 10)
    graph.metrics = Metrics()

    print("Maximum flow:", find_max_flow(graph))
    print(graph)
    print(graph.metrics)


if __name__ == "__main__":
    main()
