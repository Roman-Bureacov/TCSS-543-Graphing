from graphs import *
from collections import deque

def build_res_graph(graph: Graph):
    """
    A function to create a residual graph from the given graph
    maps nodes to a list of edges
    entry -> [Neighbor, remaining capacity, reverse edge index, Starting edge]
    """
    res_graph = {node: [] for node in graph.nodes()}

    #iterate over edges in the graph
    for u in graph.nodes():
        #iterate through all nodes with an edge starting in u
        for v in graph[u, Node]:
            if u == v:
                continue
            edge = graph[u,v]
            if edge is None:
                continue

            i = len(res_graph[u])
            j = len(res_graph[v])

            #forward edge
            res_graph[u].append([v, edge.remaining_capacity(), j, edge])
            #reverse edge
            res_graph[v].append([u, edge.flow, i, None])

    return res_graph

def DFS(res_graph, s, t, path, delta=1, metrics=None):
    marked = {s}
    stack = [(s, iter(enumerate(res_graph[s])))]
    path.clear()

    while stack:
        u, entries = stack[-1]
        for i, entry in entries:
            if metrics is not None:
                metrics.edge_examinations += 1
            v, capacity = entry[0], entry[1]
            if v in marked or capacity < delta:
                continue
            marked.add(v)
            path[v] = (u,i)
            if v == t:
                return True
            stack.append((v, iter(enumerate(res_graph[v]))))
            break
        else:
            stack.pop()
    return False
                

def BFS(res_graph, s, t, path, delta=1, metrics=None):
    marked = {s}
    queue = deque([s])
    path.clear()

    while queue:
        u = queue.popleft()
        for i, entry in enumerate(res_graph[u]):
            if metrics is not None:
                metrics.edge_examinations += 1
            v, capacity = entry[0], entry[1]
            if v in marked or capacity < delta:
                continue
            marked.add(v)
            path[v] = (u,i)
            if v == t:
                return True
            queue.append(v)
    return False


def find_max_flow(graph: Graph, s: Node | None = None, t: Node | None = None, path_finder=DFS):
    # nodes = graph.nodes()
    if s is None: s = graph.source
    if t is None: t = graph.sink
    if s == t:
        return 0
    if s is None or t is None:
        raise ValueError("Missing source or sink")

    max_flow = 0
    path = {}
    res_graph = build_res_graph(graph)

    while True:
        graph.metrics.path_searches += 1
        found = (path_finder(res_graph, s, t, path, metrics=graph.metrics)
                 if path_finder in (DFS, BFS) else path_finder(res_graph, s, t, path))
        if not found:
            break
        graph.metrics.successful_path_searches += 1
        # the Bottleneck number, starts high to ensure the minimum is chosen
        bottleneck = float("inf")
        # we are tracing the path the BFS gave us backwards
        v = t
        while v != s:
            u,i = path[v]
            bottleneck = min(bottleneck, res_graph[u][i][1])
            v = u
            
        # update edges
        v = t
        while v != s:
            u, i = path[v]
            entry = res_graph[u][i]
            entry[1] -= bottleneck
            res_graph[v][entry[2]][1] += bottleneck
            graph.metrics.edge_modifications += 1
            v = u

        max_flow += bottleneck

    # Synchronize original edges once, after all augmentations.
    for u in res_graph:
        for v, remainder, _, edge in res_graph[u]:
            if edge is not None:
                edge.flow = edge.capacity - remainder

    return max_flow



if __name__ == "__main__":
    G = generate_bipartite(10, 10, 1, 3)
    # G = generate_random(8, .7, 1, 10)
    print(G)
    print(find_max_flow(G))
    # print(find_max_flow(G, path_finder=DFS))
    print("================== NEW GRAPH ==============", G)
