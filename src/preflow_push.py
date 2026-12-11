from collections import deque
from graphs import Graph, Node, AdjacencyList, Edge, Metrics


def find_max_flow(
    graph: Graph,
    source: Node | None = None,
    sink: Node | None = None,
) -> int:
    """
    Compute maximum flow using FIFO preflow-push.

    The input graph must initially have zero flow and nonnegative capacities.
    Updates the original edges in place and returns the maximum flow value.

    This uses the `preflow-push` algorithm to solve the maximum flow problem.
    """

    if source is None: source = graph.source
    if sink is None: sink = graph.sink
    if source == sink: return 0

    nodes = graph.nodes()
    if source not in nodes or sink not in nodes:
        raise ValueError("Source and sink must belong to the graph")

    height = {node: 0 for node in nodes}
    excess = {node: 0 for node in nodes}

    height[source] = len(nodes)

    active = deque()

    def residual_capacity(node_from: Node, node_to: Node, forward: bool) -> int:
        """
        Get the capacity of the edge between two nodes,
        following the edge backwards if [forward = False]
        and treating it like a residual edge.
        """

        graph.metrics.edge_examinations += 1
        if forward:
            edge = graph[node_from, node_to]
            return edge.capacity - edge.flow
        else: # Backwards edge
            edge = graph[node_to, node_from]
            return edge.flow

    def push(node_from: Node, node_to: Node, forward: bool, amount: int) -> None:
        """
        Push flow from [node_from] to [node_to] along the edge.

        If [forward = True] then it assumes the edge is [graph[node_from, node_to]],
        and the [amount] should be added (thus actually pushing flow).

        Otherwise, [foward = False] means that we are actually removing flow from
        the [graph[node_to, node_from]] forwards pipe (i.e. pushing flow down a residual pipe instead)
        """

        if forward:
            graph[node_from, node_to].flow += amount
        else:
            graph[node_to, node_from].flow -= amount

        graph.metrics.edge_modifications += 1
        was_inactive = excess[node_to] == 0
        excess[node_from] -= amount
        excess[node_to] += amount
        if was_inactive and excess[node_to] > 0:
            if node_to != source and node_to != sink:
                active.append(node_to)

    def relabel(target: Node) -> None:
        """
        Updates the height of the node so that it is one higher than all it's neighbors
        """

        min_height = min(
            min((height[other] for other in graph[target, Node] if residual_capacity(target, other,  True) > 0), default=float("inf")),
            min((height[other] for other in graph[Node, target] if residual_capacity(target, other, False) > 0), default=float("inf")),
        )

        height[target] = min_height + 1

    # Preflow
    for node_to in graph[source, Node]:
        edge = graph[source, node_to]
        if edge.capacity <= 0: continue
        push(source, node_to, True, edge.capacity)

    # Push
    while active:
        node_from = active.popleft()

        neighbors = [(node_to,  True) for node_to in graph[node_from, Node]] + \
                    [(node_to, False) for node_to in graph[Node, node_from]]

        current = 0
        while excess[node_from] > 0:
            if current == len(neighbors):
                relabel(node_from)
                current = 0
                continue

            node_to, forward = neighbors[current]
            residual = residual_capacity(node_from, node_to, forward)

            if residual > 0 and height[node_from] == height[node_to] + 1:
                amount = min(excess[node_from], residual)
                push(node_from, node_to, forward, amount)
            else:
                current += 1

    return excess[sink]


def main():
    """ Testing function """
    import graphs
    graph = graphs.generate_bipartite(10, 10, 1, 3)
    # graph = graphs.generate_random(8, .7, 1, 10)
    graph.metrics = Metrics()

    print("Maximum flow:", find_max_flow(graph))
    print(graph)
    print(graph.metrics)


if __name__ == "__main__":
    main()
