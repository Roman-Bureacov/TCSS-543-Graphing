"""
The FIFO Preflow-push max flow algorithm
"""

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

    NOTE: This is implemented rather inefficently

    Args:
        graph: The graph to check the flow of. The flow should start at 0 on all edges.
        source: The source node to start at.
        sink: The sink node to end at.
    """

    if source is None: source = graph.source
    if sink is None: sink = graph.sink
    if source == sink: return 0

    nodes = graph.nodes()
    if source not in nodes or sink not in nodes:
        raise ValueError("Source and sink must belong to the graph")

    # Side channel storage for node properties
    height = {node: 0 for node in nodes}
    excess = {node: 0 for node in nodes}

    # The source is always the heighest
    height[source] = len(nodes)

    # Queue of nodes to process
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

        # Only add it to the queue if it wasn't in there before, and there's work to be done on it.
        if was_inactive and excess[node_to] > 0:
            if node_to != source and node_to != sink:
                active.append(node_to)

    def relabel(target: Node) -> None:
        """
        Updates the height of the node so that it is one higher than all it's neighbors
        """

        min_height = min(
            # Higher than the lowest node it goes to (and has remaining capacity)
            min((height[other] for other in graph[target, Node] if residual_capacity(target, other,  True) > 0), default=float("inf")),
            # Higher than the lowest node that goes to it (and has flow to remove)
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

        # Cache the neighbors of the node for the following loop.
        # This includes the residual edges, represented by the 'False'
        neighbors = [(node_to,  True) for node_to in graph[node_from, Node]] + \
                    [(node_to, False) for node_to in graph[Node, node_from]]

        current = 0
        # While we have flow to push,
        while excess[node_from] > 0:
            # If we have run through all of our neighbors,
            # relabel and look through them again
            if current == len(neighbors):
                relabel(node_from)
                current = 0
                continue

            # Choose a neighbor, find how much we can push there
            node_to, forward = neighbors[current]
            residual = residual_capacity(node_from, node_to, forward)

            # push as much as we can iff it's not too steep
            if residual > 0 and height[node_from] == height[node_to] + 1:
                amount = min(excess[node_from], residual)
                push(node_from, node_to, forward, amount)
            else:
                # If we cannot, we need to go higher.
                current += 1

    # The excess at the sink will be the same as the input
    # of all of the edges into it (as no flow can leave the sink)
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
