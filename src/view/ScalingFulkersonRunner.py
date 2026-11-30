from model.graph import Graphh
from controller.ScalingFulkerson import ScalingFulkerson


def main():

    graph = Graphh()

    # Construct graph using tab-separated strings.
    #<from-node>TAB<to-node>TAB<capacity>
    graph.add_edge_txt("s\tA\t10")
    graph.add_edge_txt("s\tB\t8")
    graph.add_edge_txt("A\tB\t3")
    graph.add_edge_txt("A\tt\t7")
    graph.add_edge_txt("B\tt\t10")

    # Retrieve existing Node objects.
    nodes = {node.name: node for node in graph.adj}

    source = nodes["s"]
    sink = nodes["t"]

    # Run Scaling Ford-Fulkerson.
    algorithm = ScalingFulkerson(graph)

    max_flow = algorithm.max_flow(source, sink)

    print(f"Maximum flow: {max_flow}")

    # Print final flow on each original edge.
    for u in graph.adj:
        for edge in graph.adj[u]:
            if edge.u == u:
                print(
                    f"{edge.u} -> {edge.v}: "
                    f"{edge.flow}/{edge.capacity}"
                )


if __name__ == "__main__":
    main()