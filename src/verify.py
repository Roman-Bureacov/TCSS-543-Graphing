"""Independent flow certificate: feasibility and residual min-cut."""
from graphs import Node

def verify(graph, value):
    nodes = graph.nodes()
    balance = dict.fromkeys(nodes, 0)
    residual = {u: set() for u in nodes}
    for u in nodes:
        for v in graph[u, Node]:
            e = graph[u, v]
            if not 0 <= e.flow <= e.capacity:
                raise AssertionError(f'Invalid edge flow {u}->{v}')
            balance[u] -= e.flow
            balance[v] += e.flow
            if e.capacity > e.flow: residual[u].add(v)
            if e.flow > 0: residual[v].add(u)
    for u in nodes:
        expected = -value if u == graph.source else value if u == graph.sink else 0
        if balance[u] != expected:
            raise AssertionError(f'Flow conservation failed at {u}')
    seen = {graph.source}
    stack = [graph.source]
    while stack:
        for v in residual[stack.pop()] - seen:
            seen.add(v)
            stack.append(v)
    if graph.sink in seen:
        raise AssertionError('Residual augmenting path remains')
