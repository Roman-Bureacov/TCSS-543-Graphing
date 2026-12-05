from collections import deque
from graphs import Graph, Node
import graphs

class ScalingFulkerson:
    def __init__(self, graph: Graph):
        self.graph = graph

    # ==============================
    # Find Maximum Capacity
    # ==============================

    def find_max_capacity(self) -> int:
        max_capacity = 0

        for u, v in self.graph.edges():
            max_capacity = max(
                max_capacity,
                self.graph.weight(u, v)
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

            for v in self.graph.adjacent_to(u):

                residual = (
                    self.graph.weight(u, v)
                    - self.graph.get_flow(u, v)
                )

                if residual >= delta and v not in visited:

                    visited.add(v)
                    parent[v] = (u, True)
                    queue.append(v)

            # ==============================
            # Backward Residual Edges
            # ==============================

            for v in self.graph.incoming_to(u):

                residual = self.graph.get_flow(v, u)

                if residual >= delta and v not in visited:

                    visited.add(v)
                    parent[v] = (u, False)
                    queue.append(v)

        # No augmenting path found
        if sink not in visited:
            return None

        # ==============================
        # Reconstruct Augmenting Path
        # ==============================

        path: list[tuple[Node, Node, bool]] = []

        current = sink

        while current != source:

            previous, forward = parent[current]

            if forward:
                # Original edge: previous -> current
                path.append((previous, current, True))

            else:
                # Original edge: current -> previous
                path.append((current, previous, False))

            current = previous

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
            flow = self.graph.get_flow(u, v)

            if forward:
                capacity = self.graph.weight(u, v)
                residual = capacity - flow
            else:
                residual = flow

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
            current_flow = self.graph.get_flow(u, v)

            if forward:
                self.graph.set_flow(
                    u, v, current_flow + bottleneck
                )

            else:
                self.graph.set_flow(
                    u, v, current_flow - bottleneck
                )

    # ==============================
    # Scaling Ford-Fulkerson
    # ==============================

    def max_flow(self) -> int:
        source = self.graph.source
        sink = self.graph.sink

        if source == sink:
            return 0

        nodes = set(self.graph.nodes())

        if source not in nodes or sink not in nodes:
            return 0

        # Reset all flows
        for u, v in self.graph.edges():
            self.graph.set_flow(u, v, 0)

        # Find maximum capacity
        max_capacity = self.find_max_capacity()

        if max_capacity <= 0:
            return 0

        # Largest power of two <= max_capacity
        delta = 1

        while delta * 2 <= max_capacity:
            delta *= 2

        total_flow = 0

        # Capacity scaling loop
        while delta >= 1:

            while True:

                path = self.find_augmenting_path(
                    source, sink, delta
                )

                if path is None:
                    break

                bottleneck = self.find_bottleneck(path)

                self.augment_flow(path, bottleneck)

                total_flow += bottleneck

            delta //= 2

        return total_flow

def main():

    # Create nodes
    source = Node("s")
    sink = Node("t")
    a = Node("A")
    b = Node("B")

    # Initialize concrete Graph implementation
    graph: Graph = graphs.AdjacencyList()

    # Add nodes
    for node in [source, sink, a, b]:
        if node not in graph.nodes():
            graph.add_node(node)

    # Add directed edges
    graph.add_edge(source, a, 10)
    graph.add_edge(source, b, 8)
    graph.add_edge(a, b, 3)
    graph.add_edge(a, sink, 7)
    graph.add_edge(b, sink, 10)

    # Run Scaling Ford-Fulkerson
    algorithm = ScalingFulkerson(graph)

    max_flow = algorithm.max_flow()

    print(f"Maximum flow: {max_flow}")

    # Print final flow on each original edge
    for u, v in graph.edges():
        flow = graph.get_flow(u, v)
        capacity = graph.weight(u, v)

        print(f"{u} -> {v}: {flow}/{capacity}")

    # Verify maximum flow
    expected_flow = 17

    assert max_flow == expected_flow, (
        f"Expected {expected_flow}, got {max_flow}"
    )

    # Verify edge capacity constraints
    for u, v in graph.edges():
        flow = graph.get_flow(u, v)
        capacity = graph.weight(u, v)

        assert 0 <= flow <= capacity, (
            f"Invalid flow on edge {u} -> {v}"
        )

    # Verify flow conservation
    for u in graph.nodes():

        if u == source or u == sink:
            continue

        incoming_flow = sum(
            graph.get_flow(v, u)
            for v in graph.incoming_to(u)
        )

        outgoing_flow = sum(
            graph.get_flow(u, v)
            for v in graph.adjacent_to(u)
        )

        assert incoming_flow == outgoing_flow, (
            f"Flow conservation violated at {u}"
        )

    # Verify source and sink net flow
    source_flow = sum(
        graph.get_flow(source, v)
        for v in graph.adjacent_to(source)
    ) - sum(
        graph.get_flow(v, source)
        for v in graph.incoming_to(source)
    )

    sink_flow = sum(
        graph.get_flow(v, sink)
        for v in graph.incoming_to(sink)
    ) - sum(
        graph.get_flow(sink, v)
        for v in graph.adjacent_to(sink)
    )

    assert source_flow == max_flow
    assert sink_flow == max_flow

    print("\nAll tests passed!")


if __name__ == "__main__":
    main()
