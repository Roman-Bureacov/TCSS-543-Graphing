from graphs import *
from collections import deque

def build_res_graph(graph: Graph):
    """
    A function to create a residual graph from the given flow network
    The residual graph is stored as a adjacency list, each node maps to a list of entries for each residual edge leaving the node
    entry -> [Neighbor, Residual capacity, index of matching edge, Original edge]

    Each original edge (u,v) becaomes a pair of residual edges, forward
    """
    res_graph = {node: [] for node in graph.nodes()}

    #iterate over every edge in the graph
    for u in graph.nodes():
        #iterate through all nodes with an edge starting in u
        for v in graph[u, Node]:
            if u == v:
                continue
            edge = graph[u,v]
            if edge is None:
                continue
            # index of the forward edge in node u's list
            i = len(res_graph[u])
            # index of the backward edge in node v's list
            j = len(res_graph[v])

            #forward edge: points towards node v, matching edge is at index j in node v's list
            res_graph[u].append([v, edge.remaining_capacity(), j, edge])
            #reverse edge: points towards node u, matching edge is at index i in node u's list
            res_graph[v].append([u, edge.flow, i, None])

    return res_graph

def DFS(res_graph, s, t, path, delta=1, metrics=None):
    """
        Iterative depth first search for an augmenting path from the source to the sink

        Only uses edges with a residual >= delta (Always 1 for FordFulkerson)
        Fills path[] with a map: path[v] = (u, i) -> v was reached from node u though the edge at index i in u's residual edge list.

        Returns True if we reached the sink, false otherwise
    """
    marked = {s}
    #each item on the stack is (node, iterator over the nodes residual edges)
    # This makes this implementation iterative and not recursive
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
    """
        Breadth first search for an augmenting path from the source to the sink

        Finds the path with the fewest number of edges
        Fills path[] with a map: path[v] = (u, i) -> v was reached from node u though the edge at index i in u's residual edge list.
    """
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
    """
        While an augmenting path exists, push flow along the path until no path capable of recieving flow exists
        Updates the max flow on every iteration based on the bottlneck
        Bottleneck is the minimum remaining capacity over all edges in a path

        Path_finder Defaults to DFS

    """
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

        # Push the bottlneck value along the path,
        # Forward edges residual capacity decreases (less capacity remaining)
        # Backward edge residual capacity increases (More Flow to undo)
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
