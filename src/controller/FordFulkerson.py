from model.GraphFactory import GraphFactory
from model.graph import Graphh
from collections import deque


def convert_graph(g) -> Graphh:
    graph = Graphh()
    for (u,v), capacity in g.weights.items():
        graph.add_edge(u, v, capacity)
    return graph

# Build the residual graph res_graph // hard coded rn
# implement to turn a graph into a residual graph
# node -> list of edges, each edge has (neighbor, remaining capcacity, index of reverse edge)
def build_res_graph(graph: Graphh):
    res_graph = {node: [] for node in graph.adj}

    for u in graph.adj:
        for edge in graph.adj[u]:
            if edge.u != u:
                continue
            v = edge.v
            if u == v:
                continue

            i = len(res_graph[u])
            j = len(res_graph[v])

            res_graph[u].append([v, edge.capacity, j])
            res_graph[v].append([u, 0, i])
            
    return res_graph

def ford_fulkerson(graph: Graphhi, source, sink):
    if source is None or sink is None:
        return None
    if source == sink:
        return None
    if source not in graph.adj or sink not in graph.adj:
        return None
    max_flow = 0
    path = {}
    res_graph = build_res_graph(graph)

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

if __name__ == "__main__":
    max_weight = 20
    num_vertices = 4
    G = GraphFactory.random_graph(num_vertices, .7, max_weight)
    print(G)
    graph = convert_graph(G)
    print(ford_fulkerson(graph, G.source, G.sink))
