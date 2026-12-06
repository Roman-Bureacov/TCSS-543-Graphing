from graphs import Graph, Node, Edge, AdjacencyList

def find_max_flow(
    graph: Graph, source: Node, sink: Node
) -> int:
    assert graph.valid_network()

    assign_heights(graph, source, sink)

    queue = [source]

    while len(queue) > 0:
        node = queue.pop(0)

    return sum(graph[node, sink].flow for node in graph[Node, sink])

def assign_heights(graph: Graph, source: Node, sink: Node):
    for node in graph.nodes():
        node.level = 0

    working = [sink]

    while len(working) > 0:
        node = working.pop(0)

        to_nodes = graph[Node, node]
        for n in to_nodes:
            # steepness garuntee
            assert n.level <= node.level + 1
            n.level = node.level + 1

        working.extend(to_nodes)

    # assert heights are valid
    source.level = len(graph.nodes())
    for node in graph.nodes():
        for connected in graph[node, Node]:
            assert node.level > connected.level, (
                f"steepness garuntee broken: {node.level} > {connected.level}"
            )

def distance(graph: Graph, from_node: Node):
    pass

def node_excess(graph: Graph, node: Node):
    out_of = graph[node, Node]
    into   = graph[Node, node]

    out_of_flow = sum(graph[node, towards].remaining_capacity() for towards in out_of)
    into_flow   = sum(graph[from_node, node].remaining_capacity() for from_node in into)

    return into_flow - out_of_flow

if __name__ == '__main__':
    source = Node('s')
    sink = Node('t')
    a = Node('A')
    b = Node('B')

    # Initialize graph with a fixed set of nodes
    graph: Graph = AdjacencyList({source, sink, a, b})

    # Add directed edges
    graph[source, a] = Edge(1)
    graph[source, b] = Edge(8)
    graph[a, b] = Edge(3)
    graph[a, sink] = Edge(7)
    graph[b, sink] = Edge(1)

    flow = find_max_flow(graph, source, sink)

    print(flow)



