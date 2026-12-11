import copy
from time import perf_counter_ns

import graphs
import scaling_fulkerson
import ford_fulkerson
import preflow_push

import run

graph_generation_set = {
    "random",
    "mesh",
    "bipartite",
    "import",
}

def input_options(graph_class = graphs.AdjacencyList):
    """
    Ask the stdin for input options on what type of graph to create,
    and the creation parameters.
    """

    # Query generation method
    graph_generation = None
    while not graph_generation:
        print("Types: " + ', '.join(graph_generation_set))
        graph_generation_input = input("Select graph generation method: ")
        print()

        if graph_generation_input in graph_generation_set:
            graph_generation = graph_generation_input
        else:
            print("Invalid graph generation type")

    # Query options for each type of graph
    graph = None
    print("=== Generation Options")
    if graph_generation == "random":
        n = int(input("number of nodes: "))
        p = float(input("edge probability: "))
        min_weight = int(input("minimum edge weight: "))
        max_weight = int(input("maximum edge weight: "))

        graph = graphs.generate_random(
           n,
           p,
           min_weight,
           max_weight,
           graph_class = graph_class
       )

    elif graph_generation == "mesh":
        n = int(input("number of nodes: "))

        min_weight = int(input("minimum edge weight: "))
        max_weight = int(input("maximum edge weight: "))

        aspect = float(input("aspect: "))

        source_percent = float(input("percent source edges: "))
        sink_percent = float(input("percent sink edges: "))
        triangulate = bool(input("tringulate?:"))

        graph = graphs.generate_mesh(
            n = n,
            min_weight = min_weight,
            max_weight = max_weight,
            aspect = aspect,
            percent_source_edges = source_percent,
            percent_sink_edges = sink_percent,
            triangulate = triangulate,
            graph_class = graph_class
        )

    elif graph_generation == "bipartite":
        x = int(input("number of nodes on one side: "))
        y = int(input("number of nodes on the other side: "))
        min_edges = int(input("minimum edges: "))
        max_edges = int(input("maximum edges: "))

        graph = graphs.generate_bipartite(
            x,
            y,
            min_edges,
            max_edges,
            graph_class = graph_class
        )

    elif graph_generation == "import":
        file_content = None
        while not file_content:
            path = str(input("input file: "))

            with open(path, 'r') as file:
                file_content = file.read()

        graph = graphs.import_graph(
            file_content,
            graph_class = graph_class
        )

    else:
        print(f"Graph generation method {graph_generation} is not implemented")
        raise NotImplementedError

    print()
    print("=== Graph")
    print(graph)
    return graph

if __name__ == '__main__':
    graph_base = input_options()
    print("=== Results")
    passed = run.run_algs(graph_base)
    if not passed:
        print("BUGS FOUND ABOVE!")
        exit(1)

