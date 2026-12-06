from collections import deque
from graphs import Graph, Node, Edge, AdjacencyList


class ScalingFulkerson:
    def __init__(self, graph: Graph):
        self.graph = graph

    # ==============================
    # Find Maximum Capacity
    # ==============================

    def find_max_capacity(self) -> int:

        max_capacity = 0

        for u in self.graph.nodes():

            for v in self.graph[u, Node]:

                edge = self.graph[u, v]

                max_capacity = max(
                    max_capacity,
                    edge.capacity
                )

        return max_capacity

    # ==============================
    # BFS - Find Augmenting Path
    # ==============================

    def find_augmenting_path(
        self, source: Node, sink: Node, delta: int
    ) -> list[tuple[Node, Node, bool]] | None:

        if source == sink:
            return None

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

            for v in self.graph[u, Node]:

                edge = self.graph[u, v]

                residual = edge.capacity - edge.flow

                if residual >= delta and v not in visited:

                    visited.add(v)
                    parent[v] = (u, True)
                    queue.append(v)

            # ==============================
            # Backward Residual Edges
            # ==============================

            for v in self.graph[Node, u]:

                edge = self.graph[v, u]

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
    # Find Bottleneck
    # ==============================

    def find_bottleneck(
        self, path: list[tuple[Node, Node, bool]]
    ) -> int:

        bottleneck = float("inf")

        for u, v, forward in path:

            edge = self.graph[u, v]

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
        self,
        path: list[tuple[Node, Node, bool]],
        bottleneck: int
    ) -> None:

        for u, v, forward in path:

            edge = self.graph[u, v]

            if forward:
                edge.flow += bottleneck
            else:
                edge.flow -= bottleneck

    # ==============================
    # Scaling Ford-Fulkerson
    # ==============================

    def max_flow(
        self, source: Node, sink: Node
    ) -> int:

        if source == sink:
            return 0

        C = self.find_max_capacity()

        if C == 0:
            return 0

        delta = 1

        while delta * 2 <= C:
            delta *= 2

        max_flow = 0

        while delta >= 1:

            while True:

                path = self.find_augmenting_path(
                    source, sink, delta
                )

                if path is None:
                    break

                bottleneck = self.find_bottleneck(path)

                self.augment_flow(path, bottleneck)

                max_flow += bottleneck

            delta //= 2

        return max_flow




def main():

    # Create nodes
    source = Node("s")
    sink = Node("t")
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
    algorithm = ScalingFulkerson(graph)

    max_flow = algorithm.max_flow(source, sink)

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

    print("\nAll tests passed!")


if __name__ == "__main__":
    main()
