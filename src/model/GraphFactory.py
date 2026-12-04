"""Creation of graphs.

This file is associated with creation of graphs, and is dedicated
to the GraphFactory which will make random graphs as necessary.

Note that this is dedicated to making network flow graphs

"""
import math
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
    def mesh_graph(n: int,
                   min_weight: int = 1, max_weight: int = 1,
                   aspect: float = 1,
                   percent_source_edges: float = 0.25,
                   percent_sink_edges: float = 0.25,
                   triangulate: bool = False,
                   graph_type: GraphType = GraphType.GRAPH_ADJ_LIST) -> Graph:
        """Creates a mesh graph

        For further information on what a mesh graph is:
        https://en.wikipedia.org/wiki/Lattice_graph

        The mesh graphs are generated in a grid-like fashion.
        Source node is connected to the mesh from the left.
        Sink node is connected to the mesh from the right.

        At least one node is chosen for the source and sink edges to the mesh.
        If source and sink have a cumulative percentage greater than 1, source will
        have priority on claiming nodes to connect to on the mesh.

        Args:
            n: number of nodes in the lattice (excluding source s and sink t)
            min_weight: the minimum random edge weight
            max_weight: the maximum random edge weight
            percent_source_edges: the percent of edges the source connects to on the outside of the mesh
            percent_sink_edges: the percent of edges the sink connects to on the outside of the mesh
            aspect: the aspect ratio of the lattice, width-to-height
            triangulate: if the mesh should be triangulated
            graph_type: the type of graph to generate

        Returns:
            a mesh graph with n nodes in the mesh
        """

        if n < 3: raise ValueError('mesh graph must contain at least 3 nodes')
        if (
            not (0 < percent_source_edges < 1)
            and not (0 < percent_sink_edges < 1)
        ): raise ValueError('percentages must be between 0 and 1')

        g = GraphFactory._make_graph(graph_type)

        # find dimensions of a grid fitting n nodes
        w = math.ceil(math.sqrt(n * aspect)) # see: w * h = n, where w * 1/aspect = h
        h = math.ceil(w * 1/aspect)

        # create a grid to operate on
        node_matrix: list[list[Node | None]] = [
            [None for _ in range(w)]  # width
            for _ in range(h)  # height
        ]

        # create the nodes in the grid
        for i in range(n):
            node = Node(f"n_{i}")
            g.add_node(node)
            node_matrix[math.floor(i / w)][i % w] = node
            # this will pack the nodes such that eventually the last-filled row
            # leads with at most 1 Node and ends with at least 0 None entries

        # create a run across the top (L2R) then (down) on the right side
        run1 = []
        last_row = 0
        for i in range(w - 1): # across the top, left-to-right
            run1.append(node_matrix[0][i])
        for i in range(h): # down on the right
            node = node_matrix[i][w - 1]
            if node is None:
                last_row = i # we found the last row, which may or may not be empty
                break
            run1.append(node)

        # create a run (down) on the left side, then across the bottom (L2R)
        run2 = []
        if n % w == 0: # last row is the empty one
            for i in range(1, last_row - 1): # run down on the left
                run2.append(node_matrix[i][0])
            for i in range(1, w): # run across on the bottom, left-to-right
                run2.append(node_matrix[last_row - 1][i])
        else: # last row is not empty
            for i in range(1, last_row): # run down on the left
                run2.append(node_matrix[i][0])
            for i in range(n % w): # run across on the lower-former bottom, left-to-right
                run2.append(node_matrix[last_row][i])
            for i in range(w - (n % w)): # run across on the upper-latter bottom, left-to-right
                run2.append(node_matrix[last_row - 1][i + (n % w) - 1])

        # interleave the runs
        outer_nodes: list[Node] = []
        i = 0
        while len(run1) and len(run2):
            i = (i + 1) % 2
            if i:
                outer_nodes.append(run1.pop(0))
            else:
                outer_nodes.append(run2.pop(0))
        # append any and all extra nodes
        for _ in run1: outer_nodes.append(run1.pop())
        for _ in run2: outer_nodes.append(run2.pop())

        # choose edge counts for source and sink nodes
        max_edges = len(outer_nodes)
        source_edge_count = int(
            min( # source may at most claim n - 1 edges
                max(math.ceil(percent_source_edges * max_edges), 1),
                max_edges - 1
            )
        )
        sink_edge_count = int(
            min( # sink may have at least 1 edge
                max(math.ceil(percent_sink_edges * max_edges), 1),
                max_edges - source_edge_count
            )
        )

        for i in range(source_edge_count): # make edges from source to mesh
            g.add_edge(g.source,
                outer_nodes.pop(0),
                GraphFactory.r.randint(min_weight, max_weight)
            )
        for i in range(sink_edge_count): # make edges from mesh to sink
            node = outer_nodes.pop(-1)
            g.add_edge( # mesh to sink
                node,
                g.sink,
                GraphFactory.r.randint(min_weight, max_weight)
            )
            g.add_edge( # sink to mesh (for the DFS later on)
                g.sink,
                node,
                GraphFactory.r.randint(min_weight, max_weight)
            )

        for i in range(h - 1): # add forward edges along first column
            # guarantee that the next node exists to make forward edge
            if node_matrix[i + 1][0] is None: break
            weight = GraphFactory.r.randint(min_weight, max_weight)
            # noinspection PyTypeChecker
            g.add_edge(
                node_matrix[i][0],
                node_matrix[i+1][0],
                weight
            )
            # noinspection PyTypeChecker
            g.add_edge(
                node_matrix[i + 1][0],
                node_matrix[i][0],
                weight
            )
        for j in range(w - 1): # add edges along first row
            # guarantee that the next node exists to make forward edge
            if node_matrix[0][j + 1] is None: break
            weight = GraphFactory.r.randint(min_weight, max_weight)
            # noinspection PyTypeChecker
            g.add_edge(
                node_matrix[0][j],
                node_matrix[0][j+1],
                weight
            )
            # noinspection PyTypeChecker
            g.add_edge(
                node_matrix[0][j + 1],
                node_matrix[0][j],
                weight
            )

        # add edges laterally, left and up edges
        for i in range(1, h):
            for j in range(1, w):
                if node_matrix[i][j] is None: break # guarantee node exists
                # edge up
                weight = GraphFactory.r.randint(min_weight, max_weight)
                # noinspection PyTypeChecker
                g.add_edge(
                    node_matrix[i-1][j],
                    node_matrix[i][j],
                    weight
                )
                # noinspection PyTypeChecker
                g.add_edge(
                    node_matrix[i][j],
                    node_matrix[i-1][j],
                    weight
                )
                # edge left
                weight = GraphFactory.r.randint(min_weight, max_weight)
                # noinspection PyTypeChecker
                g.add_edge(
                    node_matrix[i][j-1],
                    node_matrix[i][j],
                    weight
                )
                # noinspection PyTypeChecker
                g.add_edge(
                    node_matrix[i][j],
                    node_matrix[i][j-1],
                    weight
                )

        if triangulate:
            # add triangles to the mesh
            for r in range(1, h):
                for c in range(1, w):
                    if node_matrix[r][c] is None: break
                    # add diagonal edge to triangulate
                    weight = GraphFactory.r.randint(min_weight, max_weight)
                    # noinspection PyTypeChecker
                    g.add_edge(
                        node_matrix[r][c],
                        node_matrix[r - 1][c - 1],
                        weight
                    )
                    # noinspection PyTypeChecker
                    g.add_edge(
                        node_matrix[r - 1][c - 1],
                        node_matrix[r][c],
                        weight
                    )

        # trim backward edges to remove cycles using depth-first-search
        # in both directions, from source and from sink
        dfs_list = g.adjacent_to(g.source)
        dfs_list_reverse = g.adjacent_to(g.sink)
        for u in dfs_list_reverse:
            g.remove_edge(g.sink, u)
        visited = {g.source, g.sink} # don't add these when found
        while len(dfs_list) + len(dfs_list_reverse) > 0:
            # remove backwards edges towards source
            for _ in range(len(dfs_list)):
                u = dfs_list.pop(0)
                visited.add(u)
                v_list = g.adjacent_to(u)
                for v in v_list:
                    if v in visited: continue # node has a forward edge, skip
                    g.remove_edge(v, u) # remove backward edge
                    if (v not in visited
                        and v not in dfs_list
                        and v not in dfs_list_reverse
                    ): dfs_list.append(v)
            for _ in range(len(dfs_list_reverse)):
                v = dfs_list_reverse.pop(0)
                visited.add(v)
                u_list = g.adjacent_to(v)
                for u in u_list:
                    if u in visited: continue # node has a forward edge, skip
                    g.remove_edge(v, u) # remove backward edge
                    if (u not in visited
                        and u not in dfs_list_reverse
                        and u not in dfs_list
                    ): dfs_list_reverse.append(u)
            print()

        return g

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

