from graphs import *
from collections import deque

import random
random.seed(42)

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
            res_graph[u].append([v, edge.capacity - edge.flow, j, edge])
            #reverse edge
            res_graph[v].append([u, 0, i, None])

    return res_graph

def find_max_flow(graph: Graph, s: Node | None = None, t: Node | None = None):
    if not s: s = graph.source
    if not t: t = graph.sink

    nodes = graph.nodes()

    if s is None or t is None:
        return None
    if s == t:
        return None

    max_flow = 0
    path = {}
    res_graph = build_res_graph(graph)

    while BFS(res_graph, s, t, path):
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
            g_entry = res_graph[u][i]
            g_entry[1] -= bottleneck
            res_graph[v][g_entry[2]][1] += bottleneck
            v = u

        max_flow += bottleneck

        #update the flow
        for u in res_graph:
            for v, remainder, _, edge in res_graph[u]:
                if edge is not None:
                    edge.flow = edge.capacity - remainder

    return max_flow



def BFS(res_graph, s, t, path):
    marked = {s}
    queue = deque([s])
    path.clear()

    while queue:
        u = queue.popleft()

        for i, g_entry in enumerate(res_graph[u]):
            v, capacity = g_entry[0], g_entry[1]
            if v not in marked and capacity > 0:
                marked.add(v)
                path[v] = (u,i)
                if v == t:
                    return True
                queue.append(v)

    return False

if __name__ == "__main__":
    G = generate_bipartite(10, 10, 1, 3)
    # G = generate_random(8, .7, 1, 10)
    print(G)
    print(find_max_flow(G))
    print("================== NEW GRAPH ==============", G)
