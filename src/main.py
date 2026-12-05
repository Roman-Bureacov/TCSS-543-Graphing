import graphs

def main():
    graph_class = None
    graph_class_map = {
        "list":   graphs.AdjacencyList,
        "matrix": graphs.AdjacencyMatrix
    }



    while not graph_class:
        print("Types: " + ', '.join(graph_class_map.keys()))
        graph_type_input = input("Select graph type: ")
        print()

        if graph_type_input in graph_class_map:
            graph_class = graph_class_map[graph_type_input]
        else:
            print("Invalid graph type")

    graph_generation = None
    graph_generation_set = {
        "random",
        "mesh",
        "bipartite",
        "import",
    }



    while not graph_generation:
        print("Types: " + ', '.join(graph_generation_set))
        graph_generation_input = input("Select graph generation method: ")
        print()

        if graph_generation_input in graph_generation_set:
            graph_generation = graph_generation_input
        else:
            print("Invalid graph generation type")



    graph = None
    print("Generation options:")
    if graph_generation == "random":
        n = int(input("number of nodes: "))
        p = float(input("edge probability: "))
        min_weight = int(input("minimum edge weight: "))
        max_weight = int(input("maximum edge weight: "))

        graph = graphs.generate_random(n, p, min_weight, max_weight, graph_class = graph_class)

        # TODO: Other generation types
    else:
        print(f"Graph generation method {graph_generation} is not implemented")
        raise NotImplementedError

    # TODO: Query and run flow algorithm

    print(graph)


if __name__ == '__main__':
    main()
