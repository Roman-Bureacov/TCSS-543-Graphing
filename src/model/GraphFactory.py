"""Creation of graphs.

This file is associated with creation of graphs, and is dedicated
to the GraphFactory which will make random graphs as necessary.

Note that this is dedicated to making network flow graphs

"""
import pathlib
import random

from src.model.graph import Graph, GraphAdjacencyList, Node


class GraphFactory:
    """Factory class for creating network flow graphs.

    props:

    """

    r = random.Random()
    """The random device used by the graph factory"""

    def __init__(self):
        """Raises an exception

        This class is not to be instantiated and
        this function will raise an exception.

        Throws:
            RuntimeError: GraphFactory is a static class
        """
        raise RuntimeError('GraphFactory is a static class')

    @staticmethod
    def random_graph(n: int, p: float, max_weight: int = 1) -> Graph:
        """Creates a random graph

        Creates a random graph with n nodes. Edges are randomly weighted
        with uniform distribution, from and including 1 up to and including
        max_weight.

        Args:
            n: number of nodes in the graph (at least 2, the source and sink)
            p: probability of an edge between two nodes
            max_weight: maximum weight of any random edge in the graph, inclusive

        Raises:
            ValueError
        """

        if n < 2: raise ValueError('n must be at least 2')
        s = Node("source")
        t = Node("sink")
        g = GraphAdjacencyList(s, t)

        nodes = [ Node(f"n{i}") for i in range(n - 2) ] # create the rest of the nodes
        nodes.insert(0, s)
        nodes.append(t)
        for n_i in nodes: g.add_node(n_i)

        # the method: you can only create edges that go from low to high, but not high to low
        for i in range(n):
            for j in range(i + 1, n):
                k = GraphFactory.r.randint(0, 100)
                if k/100.0 <= p:
                    g.add_edge(
                        nodes[i],
                        nodes[j],
                        GraphFactory.r.randint(1, max_weight)
                    )

        return g

    @staticmethod
    def mesh_graph(n: int) -> Graph:
        """Creates a mesh graph

        For further information on what a mesh graph is:
        https://en.wikipedia.org/wiki/Lattice_graph

        Args:
            n: number of nodes

        Returns:
            a mesh graph with n nodes
        """
        raise NotImplementedError

    @staticmethod
    def bipartite_graph(n: int) -> Graph:
        """Creates a bipartite graph

        Args:
            n: number of nodes
        """
        raise NotImplementedError

    @staticmethod
    def range_graph(n: int, min: int, max: int) -> Graph:
        """

        Args:
            n: the number of nodes
            min: the minimum for range
            max: the maximum for range

        Returns:
            a graph with n nodes
        """
        raise NotImplementedError

    @staticmethod
    def set_seed(seed: int) -> None:
        """Sets the seed for random graphs.

        Args:
            seed: seed for random graphs
        """
        GraphFactory.r.seed(seed)
        
    @staticmethod
    def graph_from_file(file: str) -> Graph:
        """Creates a graph from an existing file
        
        The file name is read relative to the directory where src exists.
        
        Args:
            file: file name
            
        Raises:
            FileNotFoundError: if the file could not be found
        """

        root = pathlib.Path(pathlib.Path(__file__).resolve().parent / ".." / ".." / "data").resolve()
        path = pathlib.Path(root / file).resolve()

        try:
            # data structures for later building the graph
            nodes: dict[str, Node] = dict()
            edges: set[tuple[Node, Node, int]] = set()

            with open(path, "r") as f:
                text = f.read()

                for line in text.split("\n"):
                    # node_u node_v weight
                    # extract all node and edge information
                    split = line.split()
                    if len(split) == 0: break
                    u, v, w = line.split()
                    k = nodes.keys()
                    if u not in k:
                        nodes[u] = Node(u)
                    if v not in k:
                        nodes[v] = Node(v)

                    edges.add((nodes[u], nodes[v], int(w)))

            # Source and sink should be guaranteed
            s = nodes.pop("s")
            t = nodes.pop("t")
            graph = GraphAdjacencyList(s, t)
            graph.add_node(s)
            graph.add_node(t)
            for n in nodes.values():
                graph.add_node(n)

            for u, v, w in edges:
                graph.add_edge(u, v, w)

            return graph

        except FileNotFoundError:
            raise FileNotFoundError("Either file does not exist or there is no `data` directory adjacent to `src`")


