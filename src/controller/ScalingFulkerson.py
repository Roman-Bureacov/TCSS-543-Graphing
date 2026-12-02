
from collections import deque
from model.graph import Graphh, Node, Edge
from model.AlgorithmMetrics import AlgorithmMetrics

class ScalingFulkerson:

    def __init__(self, graph: Graphh):
        self.graph = graph
        self.metrics = AlgorithmMetrics()  # METRIC
    # ==============================
    # Find Maximum Capacity
    # ==============================

    def find_max_capacity(self) -> int:
        max_capacity = 0

        for u in self.graph.adj:
            for edge in self.graph.adj[u]:
                if edge.u == u:
                    max_capacity = max(max_capacity, edge.capacity)

        return max_capacity

    # ==============================
    # BFS - Find Augmenting Path
    # ==============================

    def find_augmenting_path(
        self, source: Node, sink: Node, delta: int
    ) -> list[tuple[Edge, bool]] | None:

        if source not in self.graph.adj or sink not in self.graph.adj:
            return None

        if source == sink:
            return None
        self.metrics.path_searches += 1  # METRIC

        # BFS data structures
        queue = deque([source])
        visited = {source}

        # parent[node] = (previous_node, edge, direction)
        parent: dict[Node, tuple[Node, Edge, bool]] = {}

        while queue:

            # FIFO: remove the first node
            u = queue.popleft()

            if u == sink:
                break

            for edge in self.graph.adj[u]:

                self.metrics.edge_examinations += 1  # METRIC

                if edge.u == u:
                    # Forward residual edge
                    v = edge.v
                    residual = edge.capacity - edge.flow
                    forward = True

                else:
                    # Backward residual edge
                    v = edge.u
                    residual = edge.flow
                    forward = False

                # Only traverse edges with enough residual capacity
                if residual >= delta and v not in visited:

                    visited.add(v)
                    parent[v] = (u, edge, forward)
                    queue.append(v)

        # No augmenting path found
        if sink not in visited:
            return None

        # ==============================
        # Reconstruct Augmenting Path
        # ==============================

        path: list[tuple[Edge, bool]] = []
        current = sink

        while current != source:

            previous, edge, forward = parent[current]

            path.append((edge, forward))

            current = previous

        # Reverse path into source-to-sink order
        path.reverse()

        return path

    # ==============================
    # Find Bottleneck
    # ==============================

    def find_bottleneck(
        self, path: list[tuple[Edge, bool]]
    ) -> int:

        return min(
            edge.capacity - edge.flow if forward else edge.flow
            for edge, forward in path
        )

    # ==============================
    # Augment Flow
    # ==============================

    def augment_flow(
        self, path: list[tuple[Edge, bool]], bottleneck: int
    ) -> None:

        for edge, forward in path:

            if forward:
                edge.flow += bottleneck
            else:
                edge.flow -= bottleneck

        self.metrics.augmentations += 1 # METRICS

    # ==============================
    # Scaling Ford-Fulkerson
    # ==============================

    def max_flow(self) -> int:

        source = self.graph.source
        sink = self.graph.sink

        if source is None or sink is None:
            raise ValueError("Graph is missing source or sink")

        if source == sink:
            return 0

        if source not in self.graph.adj or sink not in self.graph.adj:
            return 0

        # Reset all flows
        for u in self.graph.adj:
            for edge in self.graph.adj[u]:
                if edge.u == u:
                    edge.flow = 0

        # Find the maximum edge capacity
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

                # Find augmenting path using BFS
                path = self.find_augmenting_path(
                    source, sink, delta
                )

                # No more eligible paths
                if path is None:
                    break

                # Find bottleneck
                bottleneck = self.find_bottleneck(path)

                # Augment flow
                self.augment_flow(path, bottleneck)

                total_flow += bottleneck

            # Move to the next scaling phase
            delta //= 2

        return total_flow
