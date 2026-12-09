"""Basic correctness tests for scaling_fulkerson."""
import sys
import unittest
from pathlib import Path

# Allow running this file directly from the project root.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from graphs import Node, Edge, AdjacencyList
from scaling_fulkerson import find_max_flow, bfs, dfs


# Small networks with hand-calculated maximum flows.
CASES = [
    ("direct edge", [("s", "t", 5)], 5),
    ("bottleneck", [("s", "a", 10), ("a", "t", 3)], 3),
    ("multiple paths", [("s", "a", 10), ("s", "b", 8),
                        ("a", "b", 3), ("a", "t", 7),
                        ("b", "t", 10)], 17),
    ("no path to sink", [("s", "a", 8)], 0),
    ("zero capacity", [("s", "a", 0), ("a", "t", 5)], 0),
    ("antiparallel edges", [("s", "a", 4), ("s", "b", 2),
                            ("a", "b", 3), ("b", "a", 1),
                            ("a", "t", 2), ("b", "t", 4)], 6),
    ("residual rerouting", [("s", "a", 1), ("s", "b", 1),
                            ("a", "x", 1), ("a", "y", 1),
                            ("b", "x", 1), ("x", "t", 1),
                            ("y", "t", 1)], 2),
    ("large capacities", [("s", "a", 1000), ("a", "t", 777),
                           ("s", "t", 25)], 802),
]


class ScalingFulkersonTest(unittest.TestCase):
    def check_cases(self, solve):
        for name, edges, expected in CASES:
            with self.subTest(graph=name):
                # Create a fresh zero-flow graph for every run.
                names = {"s", "t"}
                for u, v, _ in edges:
                    names.update((u, v))
                graph = AdjacencyList({Node(n) for n in names})
                for u, v, capacity in edges:
                    graph[Node(u), Node(v)] = Edge(capacity, flow=0)

                value = solve(graph, graph.source, graph.sink)
                self.assertEqual(value, expected)

                # Check original edge capacities and flow conservation.
                balance = dict.fromkeys(names, 0)
                for u, v, capacity in edges:
                    edge = graph[Node(u), Node(v)]
                    self.assertEqual(edge.capacity, capacity)
                    self.assertGreaterEqual(edge.flow, 0)
                    self.assertLessEqual(edge.flow, capacity)
                    balance[u] -= edge.flow
                    balance[v] += edge.flow
                for n in names:
                    target = -expected if n == "s" else expected if n == "t" else 0
                    self.assertEqual(balance[n], target, f"Flow imbalance at {n}")

    def test_bfs(self):
        self.check_cases(lambda g, s, t: find_max_flow(g, s, t, search_function=bfs))

    def test_dfs(self):
        self.check_cases(lambda g, s, t: find_max_flow(g, s, t, search_function=dfs))


if __name__ == "__main__":
    unittest.main(verbosity=2)
