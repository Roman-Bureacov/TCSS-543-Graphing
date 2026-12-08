from graphs import *
from collections import deque

import random
random.seed(42)

class FordFulkerson:
    def __init__(self, graph, path_finder=BFS):
        self.graph = graph
        self.path_finder = path_finder

    def max_flow(self, s=source, t=sink):
        #replace 0 with an error 
        if s is None or t is None:
            return 0
        if s == t:
            return 0

        max_f = 0

        return max_f
        

def BFS(graph, s, t):
    path = {}
    marked = {s}
    queue = deque([s])

    while queue:
        u = queue.popleft()
        for res_edge in residual_edges(graph, u):
            v = res_edge.head
            if v not in marked and res_edge.capacity() > 0:
                marked.add(v)
                path[v] = res_edge
                if v == t:
                    return reverse_path(path, s, t)
                queue.append(v)                
    return None

def DFS(graph, s, t):
    return False

def reverse_path(path, s, t):
    aug_path = []
    v = t
    while v != s:
        re = parent[v]
        path.append(re)
        v = re.tail
    path.reverse()
    return path 

def residual_edges(graph, u):
    """
        returns a list with all residual edges leaving a node, u, in the graph
    """
    res_edges = []
    for v in graph[u, Node]:
        edges.append(ResidualEdge(graph[u, v], u, v, True))
    for v in graph[Node, u]:
        edges.append(ResidualEdge(graph[v, u], u, v, False))
    return res_edges

if __name__ == "__main__":
    # G = generate_bipartite(10, 10, 1, 3)
    # # G = generate_random(8, .7, 1, 10)
    # print(G)
    # print(ford_fulkerson(G, source, sink))
    print("================== NEW GRAPH ==============", G)
