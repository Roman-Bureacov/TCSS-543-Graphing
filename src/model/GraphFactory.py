"""Creation of graphs.

This file is associated with creation of graphs, and is dedicated
to the GraphFactory which will make random graphs as necessary.

Note that this is dedicated to making network flow graphs

"""
import pathlib
import random
from enum import Enum

from src.model.graph import Graph, GraphAdjacencyList, Node, GraphAdjacencyMatrix


class GraphFactory:
    """Factory class for creating network flow graphs.

    props:

    """

    r = random.Random()
    """The random device used by the graph factory"""

    class GraphType(Enum):
        """Enumeration of graph types that can be made by this factory"""

        GRAPH_ADJ_LIST = 0
        """Constant to create an adjacency list"""

        GRAPH_ADJ_MAT = 1
        """Constant to create an adjacency matrix"""


    def __init__(self):
        """Raises an exception

        This class is not to be instantiated and
        this function will raise an exception.

        Throws:
            RuntimeError: GraphFactory is a static class
        """
        raise RuntimeError('GraphFactory is a static class')

    @staticmethod
    def random_graph(n: int, p: float,
                     min_weight: int = 1, max_weight: int = 1,
                     graph_type: GraphType = GraphType.GRAPH_ADJ_LIST) -> Graph:
        """Creates a random graph

        Creates a random graph with n nodes. Edges are randomly weighted
        with uniform distribution, from and including 1 up to and including
        max_weight.

        Args:
            n: number of nodes in the graph (at least 2, the source and sink)
            p: probability of an edge between two nodes
            min_weight: the minimum weight of any random edge in the graph, inclusive
            max_weight: maximum weight of any random edge in the graph, inclusive
            graph_type: the type of graph to make

        Raises:
            ValueError
        """

        if n < 2: raise ValueError('n must be at least 2')
        if min_weight > max_weight: raise ValueError("min weight is less than max weight")
        if min_weight < 1: raise ValueError("min weight must be at least 1")

        g = GraphFactory._make_graph(graph_type)
        nodes = [ Node(f"n{i}") for i in range(n - 2) ] # create the rest of the nodes
        for n_i in nodes: g.add_node(n_i)
        # after adding the rest of the nodes, make the list complete
        nodes.insert(0, g.source)
        nodes.append(g.sink)

        # the method: you can only create edges that go from low to high, but not high to low
        for i in range(n):
            for j in range(i + 1, n):
                k = GraphFactory.r.randint(0, 100)
                if k/100.0 <= p:
                    g.add_edge(
                        nodes[i],
                        nodes[j],
                        GraphFactory.r.randint(min_weight, max_weight)
                    )

        return g

    @staticmethod
    def mesh_graph(n: int, ) -> Graph:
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
    def bipartite_graph(
            x: int, y: int,
            min_edges: int = 1, max_edges: int = 3,
            graph_type: GraphType = GraphType.GRAPH_ADJ_LIST) -> Graph:
        """Creates a bipartite graph

        Args:
            x: number of nodes in the left of the bipartite graph
            y: number of nodes in the right of the bipartite graph
            min_edges: minimum number of edges required per node in x to y
            max_edges: the maximum number of edges per node in x to y
            graph_type: the type of graph to create

        Raises:
            ValueError: if x, y < 1, for there must be at least one matching

        Returns:
            A solvable bipartite graph
        """
        if x < 1 or y < 1: raise ValueError('there must be enough nodes to make at least one stable matching')
        if max_edges < min_edges: raise ValueError('illegal condition: max edges < min edges')
        if min_edges < 0: raise ValueError('illegal condition: min edges < 0')

        g = GraphFactory._make_graph(graph_type)

        s = g.source
        t = g.sink
        set_x = {Node(f"n{i}") for i in range(x)}
        set_y = {Node(f"n{x + i}") for i in range(y)}

        # add to graph
        for n in {s, t}:
            g.add_node(n)
        for n in set_x:
            g.add_node(n)
            g.add_edge(s, n, 1)
        for n in set_y:
            g.add_node(n)
            g.add_edge(n, t, 1)

        # guarantee some matchings
        _set_y = list(set_y) # a duplicate list to manipulate
        for n in set_x:
            if len(_set_y) == 0: break
            for i in range(GraphFactory.r.randint(min_edges, max_edges)):
                if len(_set_y) == 0: break
                i = GraphFactory.r.randint(0, len(_set_y) - 1)
                _y = _set_y.pop(i)
                g.add_edge(n, _y, 1)

        # make random extra matchings to make the solution less obvious
        _set_y = list(set_y)  # a duplicate list to manipulate
        for n in set_x:
            for i in range(GraphFactory.r.randint(1, 3)): # 1-3 random edges out of x to y
                i = GraphFactory.r.randint(0, len(_set_y) - 1)
                _y = _set_y[i]
                g.add_edge(n, _y, 1)

        return g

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

    @staticmethod
    def _make_graph(graph_type: GraphType) -> Graph:
        """Creates an empty graph to work with

        instantiates with nodes source s and sink t already defined
        and added to the graph

        Args:
            graph_type: the type of graph to create

        Returns:
            an empty graph
        """

        s = Node("s")
        t = Node("t")
        match graph_type:
            case GraphFactory.GraphType.GRAPH_ADJ_LIST: g = GraphAdjacencyList(s, t)
            case GraphFactory.GraphType.GRAPH_ADJ_MAT: g = GraphAdjacencyMatrix(s, t)

        g.add_node(s)
        g.add_node(t)
        return g

