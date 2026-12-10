import copy
from time import perf_counter_ns

import graphs
import scaling_fulkerson
import ford_fulkerson
import preflow_push

graph_class_map = [
    ("list",   graphs.AdjacencyList),
    ("matrix", graphs.AdjacencyMatrix),
]
graph_generation_set = {
    "random",
    "mesh",
    "bipartite",
    "import",
}
algos = [
    ("scaling fulkerson", scaling_fulkerson.find_max_flow),
    ("ford fulkerson", ford_fulkerson.find_max_flow),
    ("preflow-push", preflow_push.find_max_flow),
]



def input_options(graph_class = graphs.AdjacencyList):
    # Generate graph

    graph_generation = None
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
    print("Graph:")
    print(graph)
    return graph

def run_tests(graph):
    # Run algoritms on provided graph

    flows = []
    for (name, find_max_flow) in algos:
        print(f"running {name}")
        # copy the graph so that the algorithm can mess with the edge values
        graph_copy = copy.deepcopy(graph)
        graph_copy.metrics = graphs.Metrics()

        start = perf_counter_ns()
        max_flow = find_max_flow(graph_copy, graph_copy.source, graph_copy.sink)
        runtime = (perf_counter_ns() - start) / 1000_000

        print(f"{name}:", graph_copy.metrics)
        print(f"max flow:", max_flow)

        flows.append((name, max_flow, runtime))

        print(f"{name} took {runtime:.07}ms")
        print()

    if len(set(flow for (_, flow, _) in flows)) != 1:
        print(f"DIVERGENT FLOWS!")
        return False, flows

    return True, flows

if __name__ == '__main__':
    graph_base = input_options()

    flows = {backing: [] for (backing, _) in graph_class_map}
    passed = True
    for (backing, graph_class) in graph_class_map:
        graph = graphs.copy_graph(graph_base, graph_class)
        this_passed, this_flows = run_tests(graph)
        passed = passed and this_passed

        flows[backing].extend(this_flows)

    print()
    divergent = False
    for backing in flows:
        for (name, flow, time) in flows[backing]:
            print(f"{name} with {backing} :: {flow} flow in {time:.07}ms")

        if len(set(f for (_, f, _) in flows[backing])) != 1:
            divergent = True

    print()
    if divergent: print("GRAPH BACKEND DIVERGED ALGORITHMS!")

    if not passed or divergent:
        print("Failed to pass!")
        exit(1)

