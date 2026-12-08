from collections import deque
from typing import Literal

SearchMethod = Literal["bfs", "dfs"]
from graphs import Graph, Node, Edge, AdjacencyList


# ==============================
# Find Maximum Capacity
# ==============================

def find_max_capacity(graph: Graph) -> int:
    max_capacity = 0

    for u in graph.nodes():
        for v in graph[u, Node]:
            edge = graph[u, v]
            max_capacity = max(
                max_capacity,
                edge.capacity
            )

    return max_capacity

# ==============================
# BFS - Find Augmenting Path
# ==============================

def find_augmenting_path(
    graph, source: Node, sink: Node, delta: int
) -> list[tuple[Node, Node, bool]] | None:

    if source == sink:
        return None
    graph.metrics.path_searches += 1

    queue = deque([source])
    visited = {source}

    parent: dict[Node, tuple[Node, bool]] = {}

    while queue:
        u = queue.popleft()
        if u == sink:
            break

        # ==============================
        # Forward Residual Edges
        # ==============================

        for v in graph[u, Node]:
            graph.metrics.edge_examinations += 1
            edge = graph[u, v]
            residual = edge.capacity - edge.flow

            if residual >= delta and v not in visited:
                visited.add(v)
                parent[v] = (u, True)
                queue.append(v)

        # ==============================
        # Backward Residual Edges
        # ==============================

        for v in graph[Node, u]:
            graph.metrics.edge_examinations += 1 
            edge = graph[v, u]
            residual = edge.flow

            if residual >= delta and v not in visited:
                visited.add(v)
                parent[v] = (u, False)
                queue.append(v)

    # No augmenting path exists
    if sink not in visited:
        return None

    # ==============================
    # Reconstruct Augmenting Path
    # ==============================
    graph.metrics.successful_path_searches += 1
    return reconstruct_path(parent, source, sink)


def reconstruct_path(
    parent: dict[Node, tuple[Node, bool]], source: Node, sink: Node
) -> list[tuple[Node, Node, bool]]:
    path = []
    v = sink

    while v != source:
        u, forward = parent[v]

        if forward:
            path.append((u, v, True))
        else:
            path.append((v, u, False))

        v = u

    path.reverse()

    return path

# ==============================
# DFS - Find Augmenting Path
# ==============================

def residual_neighbors(graph: Graph, u: Node, delta: int):
    # Examine edges lazily, so DFS can descend immediately.
    for v in graph[u, Node]:
        graph.metrics.edge_examinations += 1
        edge = graph[u, v]
        if edge.capacity - edge.flow >= delta:
            yield v, True

    for v in graph[Node, u]:
        graph.metrics.edge_examinations += 1
        edge = graph[v, u]
        if edge.flow >= delta:
            yield v, False


def find_augmenting_path_dfs(
    graph: Graph, source: Node, sink: Node, delta: int
) -> list[tuple[Node, Node, bool]] | None:
    if source == sink:
        return None

    graph.metrics.path_searches += 1
    visited = {source}
    parent: dict[Node, tuple[Node, bool]] = {}

    # Each stack frame retains its neighbor iterator while descending.
    stack = [(source, iter(residual_neighbors(graph, source, delta)))]

    while stack:
        u, neighbors = stack[-1]

        if u == sink:
            graph.metrics.successful_path_searches += 1
            return reconstruct_path(parent, source, sink)

        try:
            v, forward = next(neighbors)
        except StopIteration:
            stack.pop()
            continue

        if v in visited:
            continue

        visited.add(v)
        parent[v] = (u, forward)
        stack.append((v, iter(residual_neighbors(graph, v, delta))))

    return None


# ==============================
# Find Bottleneck
# ==============================

def find_bottleneck(
    graph, path: list[tuple[Node, Node, bool]]
) -> int:
    bottleneck = float("inf")
    for u, v, forward in path:
        edge = graph[u, v]

        if forward:
            residual = edge.capacity - edge.flow
        else:
            residual = edge.flow

        bottleneck = min(bottleneck, residual)

    return int(bottleneck)

# ==============================
# Augment Flow
# ==============================

def augment_flow(
    graph,
    path: list[tuple[Node, Node, bool]],
    bottleneck: int
) -> None:
    for u, v, forward in path:
        edge = graph[u, v]

        if forward:
            edge.flow += bottleneck
        else:
            edge.flow -= bottleneck

# ==============================
# Scaling Ford-Fulkerson
# ==============================

def find_max_flow(
    graph: Graph, source: Node | None = None, sink: Node | None = None,
    search_method: SearchMethod = "dfs"
) -> int:
    if search_method == "bfs":
        search = find_augmenting_path
    elif search_method == "dfs":
        search = find_augmenting_path_dfs
    else:
        raise ValueError("search_method must be 'bfs' or 'dfs'")

    if not source: source = graph.source
    if not sink: sink = graph.sink

    if source == sink:
        return 0

    C = find_max_capacity(graph)
    if C == 0:
        return 0

    delta = 1
    while delta * 2 <= C:
        delta *= 2

    max_flow = 0
    while delta >= 1:
        while True:
            path = search(
                graph, source, sink, delta
            )
            if path is None:
                break

            bottleneck = find_bottleneck(graph, path)
            augment_flow(graph, path, bottleneck)
            max_flow += bottleneck

        delta //= 2

    return max_flow

def main():
    # Create nodes
    source = Node('s')
    sink = Node('t')
    a = Node("A")
    b = Node("B")

    # Initialize graph with a fixed set of nodes
    graph: Graph = AdjacencyList({source, sink, a, b})

    # Add directed edges
    graph[source, a] = Edge(capacity=10, flow=0)
    graph[source, b] = Edge(capacity=8, flow=0)
    graph[a, b] = Edge(capacity=3, flow=0)
    graph[a, sink] = Edge(capacity=7, flow=0)
    graph[b, sink] = Edge(capacity=10, flow=0)

    # Run Scaling Ford-Fulkerson
    max_flow = find_max_flow(graph, source, sink)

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
        if u == graph.source or u == sink:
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
        graph[graph.source, v].flow
        for v in graph[graph.source, Node]
    ) - sum(
        graph[v, graph.source].flow
        for v in graph[Node, graph.source]
    )

    # Verify sink net flow
    sink_flow = sum(
        graph[v, graph.sink].flow
        for v in graph[Node, graph.sink]
    ) - sum(
        graph[graph.sink, v].flow
        for v in graph[graph.sink, Node]
    )

    assert source_flow == max_flow
    assert sink_flow == max_flow

    print("\nAll tests passed!")

if __name__ == "__main__":
    main()
