from model.graph import Graph, Node, Graphh
from controller.ScalingFulkerson import ScalingFulkerson


def main():

    # Create nodes
    source = Node("s")
    sink = Node("t")
    a = Node("A")
    b = Node("B")

    # Initialize concrete Graph implementation
    graph: Graph = Graphh(source, sink)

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

    max_flow = algorithm.max_flow(source, sink)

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
