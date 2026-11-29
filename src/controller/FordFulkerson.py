from model.GraphFactory import GraphFactory
from collections import deque
max_weight = 20
num_vertices = 4
# G = GraphFactory.random_graph(num_vertices, .7, max_weight)
# print(G)


# Build the residual graph res_graph // hard coded rn
# implement to turn a graph into a residual graph
# node -> list of edges, each edge has (neighbor, remaining capcacity, index of reverse edge)
def build_res_graph():
    res_graph = {
        "s": [
            ["v", 100, 0],
            ["u", 100, 0]
        ],
        "v": [
            ["s", 0, 0],
            ["u", 100, 1],
            ["t", 100, 0]
        ],
        "u": [
            ["s", 0, 1],
            ["v", 0, 1],
            ["t", 100, 1]
        ],
        "t": [
            ["v", 0, 2],
            ["u", 0, 2],
        ]
    }
    return res_graph

def ford_fulkerson(source, sink):
    max_flow = 0
    path = {}
    res_graph = build_res_graph()

    while BFS(res_graph, source, sink, path):
        # this is just a high number to start
        path_flow = 100000

       # we are tracing the path the BFS gave us backwards
        v = sink
        while v != source:
            u,i = path[v]
            path_flow = min(path_flow, res_graph[u][i][1])
            v = u
    # update edges    
        v = sink
        while v != source:
            u, i = path[v]
            edge = res_graph[u][i]
            edge[1] -= path_flow
            res_graph[v][edge[2]][1] += path_flow
            v = u

        max_flow += path_flow
        
    return max_flow



def BFS(res_graph, source, sink, path):
    marked = {source}
    queue = deque([source])
    path.clear()

    while queue:
        u = queue.popleft()

        for i in range(len(res_graph[u])):
            v, capacity, _ = res_graph[u][i]
            if v not in marked and capacity > 0:
                marked.add(v)
                path[v] = (u,i)
                if v == sink:
                    return True
                queue.append(v)

    return False

print(ford_fulkerson("s", "t"))
