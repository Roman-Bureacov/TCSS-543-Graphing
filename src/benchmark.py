"""One 100-run max-flow experiment. No configuration or third-party packages."""
import csv
import random
from dataclasses import asdict
from pathlib import Path
from time import perf_counter_ns

from graphs import Node, Edge, Metrics, AdjacencyList, generate_mesh, generate_random
import ford_fulkerson as ff
import scaling_fulkerson as sff
from main import algos as existing_algos
from verify import verify

# Explicitly select both path-finding methods; reuse the registered Preflow-Push.
algos = [
    ('FF-BFS', lambda g, s, t: ff.find_max_flow(g, s, t, path_finder=ff.BFS)),
    ('FF-DFS', lambda g, s, t: ff.find_max_flow(g, s, t, path_finder=ff.DFS)),
    ('SFF-BFS', lambda g, s, t: sff.find_max_flow(g, s, t, search_function=sff.bfs)),
    ('SFF-DFS', lambda g, s, t: sff.find_max_flow(g, s, t, search_function=sff.dfs)),
    ('Preflow-Push', dict(existing_algos)['preflow-push']),
]


def generate_structure(topology, size, seed):
    """Return node names and directed edges, without capacities."""
    rng = random.Random(seed)
    if topology == 'Bipartite':
        # Divide nodes into two groups, excluding source and sink
        left = [f'L{i}' for i in range((size - 2) // 2)]
        right = [f'R{i}' for i in range(size - 2 - len(left))]

        # Randomly connect left to right nodes with 20% probability
        edges = {(u, v) for u in left for v in right if rng.random() < 0.2}

        # Make sure every left node has at least one outgoing edge
        for u in left:
            if not any(a == u for a, b in edges):
                edges.add((u, rng.choice(right)))
        
        # Make sure every right node has at least one incoming edge
        for v in right:
            if not any(b == v for a, b in edges):
                edges.add((rng.choice(left), v))

        # Connect source to left nodes and right nodes to sink
        edges.update(('s', u) for u in left)
        edges.update((v, 't') for v in right)
        return sorted(['s', 't'] + left + right), sorted(edges)

    if topology == 'FixedDegree':
        names = ['s', 't'] + [f'n{i}' for i in range(size - 2)]

        # Each node has 5 outgoing edges, except the sink.
        edges = [(u, v) for u in names if u != 't'
                 for v in rng.sample([v for v in names if v not in (u, 's')], 5)]
        return sorted(names), sorted(edges)

    if topology == 'Mesh':
        # Adjust the number of interior nodes to form a square grid
        interior = {50: 49, 100: 100, 200: 196}[size]
        graph = generate_mesh(interior, 1, 1, rand=rng)
    else:  # Random directed acyclic graph (existing generator).
        graph = generate_random(size, 10 / (size - 1), 1, 1, rand=rng)

    names = sorted(str(u) for u in graph.nodes())
    edges = sorted((str(u), str(v)) for u in graph.nodes() for v in graph[u, Node])
    return names, edges


def generate_graphs():
    """Generate 12 base structures and 20 weighted inputs."""
    for ti, topology in enumerate(('Bipartite', 'FixedDegree', 'Mesh', 'Random'), 1):
        for si, size in enumerate((50, 100, 200), 1):
            seed = 5432026 + 1000 * ti + 10 * si
            names, pairs = generate_structure(topology, size, seed)
            capacity_rng = random.Random(seed + 1000000)
            weights = [capacity_rng.random() for _ in pairs]
            # Reuse the same edges and random weights across capacity levels.
            for C in ((100, 10, 1000) if size == 100 else (100,)):
                edges = [(u, v, 1 + int(q * C)) for (u, v), q in zip(pairs, weights)]
                yield topology, size, C, seed, names, edges


def fresh_graph(names, edges):
    """Every solver starts with the same graph and zero flow."""
    nodes = {name: Node(name) for name in names}
    graph = AdjacencyList(set(nodes.values()))
    for u, v, capacity in edges:
        graph[nodes[u], nodes[v]] = Edge(capacity)
    graph.metrics = Metrics()
    return graph


def main():
    # Generate all input graphs for the experiment
    inputs = list(generate_graphs())

    # Save results.csv in the project root directory
    output = Path(__file__).resolve().parents[1] / 'results.csv'

    # Columns to export, including algorithm performance metrics
    fields = ['graph_id', 'topology', 'target_nodes', 'nodes', 'edges', 'density',
              'capacity_max_requested', 'min_capacity', 'max_capacity', 'structure_seed',
              'algorithm', 'runtime_ms', 'max_flow', 'verified'] + list(asdict(Metrics()))

    count = 0
    # Use a fixed seed to keep the execution order reproducible
    order_rng = random.Random(543) 

    # Total number of algorithm executions
    total = len(inputs) * len(algos)
    print('Algorithms:', ', '.join(label for label, _ in algos))
    print(f'{len(inputs)} graphs x {len(algos)} algorithms = {total} runs')
    with output.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()

        # Run the experiment on each generated graph
        for topology, size, C, seed, names, edges in inputs:
            graph_id = f'{topology}-S{size}_C{C}'
            capacities = [c for _, _, c in edges]
            expected = None

            # Randomize algorithm order to reduce execution order bias
            order = list(algos)
            order_rng.shuffle(order)

            for label, solve in order:

                # Create a fresh graph so every algorithm starts with zero flow
                graph = fresh_graph(names, edges)

                # Measure algorithm runtime in milliseconds
                start = perf_counter_ns()
                value = solve(graph, graph.source, graph.sink)
                runtime = (perf_counter_ns() - start) / 1_000_000

                # Collect metrics before verification
                metrics = asdict(graph.metrics)  # before verification
                verify(graph, value)  # capacity, conservation, residual optimality
                if expected is None:
                    expected = value

                # All algorithms should return the same maximum flow.
                if value != expected or value <= 0:
                    raise ValueError(f'Unexpected max flow on {graph_id}: {value}')

                # Export graph properties and algorithm results   
                writer.writerow(dict(graph_id=graph_id, topology=topology,
                    target_nodes=size, nodes=len(names), edges=len(edges),
                    density=len(edges)/(len(names)*(len(names)-1)),
                    capacity_max_requested=C, min_capacity=min(capacities),
                    max_capacity=max(capacities), structure_seed=seed,
                    algorithm=label, runtime_ms=runtime,
                    max_flow=value, verified=True, **metrics))

                # Save results immediately after each execution
                f.flush()
                count += 1
                # Log
                print(f'[{count}/{total}] {graph_id} {label}: '
                      f'{runtime:.3f} ms, flow={value}', flush=True)
    print(f'Finished {count} verified executions. Results: {output}')


if __name__ == '__main__':
    main()
