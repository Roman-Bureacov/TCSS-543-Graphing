from graphs import *
from collections import deque

def find_max_flow(graph: Graph, s: Node | None = None, t: Node | None = None, path_finder=None):
    if not s: s = graph.source
    if not t: t = graph.sink

    nodes = graph.nodes()
    #CHANGE THIS TO DFS
    if path_finder is None:
        path_finder = BFS
        
    if s is None or t is None:
        return None
    if s == t:
        return None

    graph.add_residual_edges()
    max_flow = 0

    while True:
        parent = path_finder(graph, s, t)
        if parent is None:
            break

        path = reverse_path(parent, s, t)
        bottleneck = find_bottleneck(graph, path)

        for u, v in path:
            graph[u, v].add_flow(bottleneck)
        max_flow += bottleneck
        
    return max_flow

def DFS(graph, s, t):
    #TODO
    return 0

def BFS(graph, s, t):
    parent = {}
    marked = {s}
    queue = deque([s])

    while queue:
        u = queue.popleft()
        for v in graph[u, Node]:
            edge = graph[u, v]
            if v in marked or edge.remaining_capacity() <= 0:
                continue

            marked.add(v)
            parent[v] = u
            if v == t:
                return parent
            queue.append(v)
            
    return None

def reverse_path(parent, s ,t):
    """
        returns the reversed augmented path
    """
    aug_path = []
    v = t
    while v != s:
        u = parent[v]
        aug_path.append((u,v))
        v = u
        
    aug_path.reverse()
    return aug_path


def find_bottleneck(graph, path):
    """
        returns the bottlneck of an augmented path
    """

    bottleneck = float("inf")
    for u, v in path:
        bottleneck = min(bottleneck, graph[u,v].remaining_capacity())
    print("THE BOTTLNECK IS ", bottleneck)
    return bottleneck

if __name__ == "__main__":
    G = generate_bipartite(10, 10, 1, 3)
    # G = generate_random(8, .7, 1, 10)
    print(G)
    print(find_max_flow(G))
    print("================== NEW GRAPH ==============", G)
