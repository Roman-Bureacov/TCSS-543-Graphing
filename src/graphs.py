"""Code for the generic graph data structure.

The purpose of this code is to create working code for graphs.
Contained is an abstract class for graphs, alongside a concrete
implementation being that of an adjacency list and an
adjacency matrix.

notation is: edges are (u, v) where an edge goes from u to v

"""

from abc import abstractmethod, ABC
from typing import override

import math
import pathlib
import random
from enum import Enum

Node = str

class Graph(ABC):
    """An abstract class for a network flow graph

    Network flow graphs are guaranteed to have no cycles.
    They have one source node s, and one sink node t.
    """

    source: Node
    sink: Node

    def __init__(self, source: Node, sink: Node):
        """Initialize the network flow graph

        Args:
            source: the flow source node
            sink: the flow sink node
        """
        self.source = source
        self.sink = sink

    @abstractmethod
    def adjacent_to(self, u: Node) -> list[Node]:
        """Returns the adjacent nodes

        Only returns nodes to which u can travel to.

        Args:
            u: the node to consider

        Returns:
            a list of nodes adjacent to u
        """
        raise NotImplementedError

    @abstractmethod
    def weight(self, u: Node, v: Node) -> int:
        """Return the capacity of the edge (u,v)

        Args:
            u: a node
            v: an adjacent node

        Returns:
            the capacity of the edge (u,v).

        Throws:
            ValueError: if the edge doesn't exist
        """
        raise NotImplementedError

    @abstractmethod
    def add_node(self, u: Node) -> None:
        """Add a node to the graph

        Args:
            u: a node
        """
        raise NotImplementedError

    @abstractmethod
    def remove_node(self, u: Node) -> None:
        """Remove a node from the graph

        Args:
            u: a node

        Throws:
            ValueError: if the node doesn't exist in the graph
        """
        raise NotImplementedError

    @abstractmethod
    def add_edge(self, u: Node, v: Node, weight: int) -> None:
        """Add an edge to the graph

        Args:
            u: a node
            v: a node
            weight: the edge weight

        Throws:
            ValueError: if the nodes don't exist in the graph
        """
        raise NotImplementedError

    @abstractmethod
    def remove_edge(self, u: Node, v: Node) -> None:
        """Remove an edge from the graph

        Args:
            u: a node
            v: a node

        Throws:
            ValueError: if the edge doesn't exist in the graph
        """
        raise NotImplementedError

    @abstractmethod
    def nodes(self) -> list[Node]:
        """Returns the list of nodes in this graph

        Returns:
            a list of nodes
        """
        raise NotImplementedError

    @abstractmethod
    def edges(self) -> list[tuple[Node, Node]]:
        """Returns the list of edges in this graph

        Returns:
            a list of edges
        """
        raise NotImplementedError

    @abstractmethod
    def __str__(self) -> str:
        """Return a string representation of the graph

        Returns:
            string representation of the graph
        """
        raise NotImplementedError

    # ##TODO
    # @abstractmethod
    # def incoming_to(self, u: Node) -> list[Node]:
    #     """Return all nodes v with an original edge (v, u).
    #     adjacent_to only returns nodes with a forward edge (u, v).
    #     this method is needed for the backward edges in the residual graph.
    #     """
    #     raise NotImplementedError

    # ##TODO
    # @abstractmethod
    # def get_flow(self, u: Node, v: Node) -> int:
    #     """Return the current flow on the directed edge (u, v)."""
    #     raise NotImplementedError

    # ##TODO
    # @abstractmethod
    # def set_flow(self, u: Node, v: Node, flow: int) -> None:
    #     """Set the current flow on the directed edge (u, v)."""
    #     raise NotImplementedError

class ResidualGraph(Graph):
    """Creates a residual graph from an existing graph

    The residual graph is immutable, but the flow can be adjusted freely.

    """

    def __init__(self, graph: Graph):
        """Creates a residual graph from an existing graph

        The residual graph does not permit permutating the edges or nodes.

        Args:
            graph: the existing graph to turn into a residual graph
        """
        super().__init__(graph.source, graph.sink)
        self.graph = graph
        self.residual_edges = {}

        self._add_residual_edges()

    def _add_residual_edges(self) -> None:
        """Adds residual edges to the graph
        """
        for e in self.graph.edges():
            u, v = e

            self.residual_edges[(u, v)] = 0
            self.residual_edges[(v, u)] = 0

    def flow(self, u: Node, v: Node) -> tuple[int, int]:
        """Returns the u-v flow in this residual graph.

        Args:
            u: a node
            v: another node

        Returns:
            a tuple, where the first number is the u-v flow, and the second number is the v-u flow
        """
        return self.residual_edges[(u, v)], self.residual_edges[(v, u)]

    def add_flow(self, u: Node, v: Node, flow: int) -> None:
        """Add flow to an edge in the graph

        Args:
            u: a node
            v: a node
            flow: the positive-number flow to add

        """
        if flow > self.graph.weight(u, v):
            raise ValueError("flow over capacity")
        if flow < 0:
            raise ValueError("flow must be positive")

        self.residual_edges[(u, v)] = max(flow - self.residual_edges[(v, u)] , 0)
        self.residual_edges[(v, u)] = min(flow + self.residual_edges[(v, u)] , self.graph.weight(u, v))
    @override
    def adjacent_to(self, u: Node) -> list[Node]:
        return self.graph.adjacent_to(u)

    @override
    def weight(self, u: Node, v: Node) -> int:
        raise RuntimeError("Cannot modify residual graph")

    @override
    def add_node(self, u: Node) -> None:
        raise RuntimeError("Cannot modify residual graph")

    @override
    def remove_node(self, u: Node) -> None:
        raise RuntimeError("Cannot modify residual graph")

    @override
    def add_edge(self, u: Node, v: Node, weight: int) -> None:
        raise RuntimeError("Cannot modify residual graph")

    @override
    def remove_edge(self, u: Node, v: Node) -> None:
        raise RuntimeError("Cannot modify residual graph")

    @override
    def nodes(self) -> list[Node]:
        return self.graph.nodes()

    @override
    def edges(self) -> list[tuple[Node, Node]]:
        return self.graph.edges()

    @override
    def __str__(self) -> str:
        return self.graph.__str__()


class AdjacencyList(Graph):
    """A graph represented by an adjacency list
    """

    def __init__(self):
        source = Node("s")
        sink = Node("t")
        super().__init__(source, sink)
        self.list: dict[Node, dict[Node, int]] = {
            source: dict(),
            sink : dict()
        }

    @override
    def adjacent_to(self, u: Node) -> list[Node]:
        return list(self.list[u].keys())

    @override
    def weight(self, u: Node, v: Node) -> int:
        return self.list[u][v]

    @override
    def add_node(self, u: Node) -> None:
        self.list[u] = dict()

    @override
    def remove_node(self, u: Node) -> None:
        del self.list[u]
        for key in self.list.key():
            if u in self.list[key]:
                del self.list[key][u]

    @override
    def add_edge(self, u: Node, v: Node, weight: int) -> None:
        self.list[u][v] = weight

    @override
    def remove_edge(self, u: Node, v: Node):
        del self.list[u][v]

    @override
    def nodes(self) -> list[Node]:
        return list(self.list.keys())

    @override
    def edges(self) -> list[tuple[Node, Node]]:
        ret = []

        for (start, connections) in self.list.items():
            ret += [(start, end) for end in connections.keys()]

        return ret

    @override
    def __str__(self) -> str:
        # make node string
        node_str = ', '.join([str(u) for u in self.nodes()])

        edge_count = 0
        edges_str = ""
        for (start, connections) in self.list.items():
            for (end, weight) in connections.items():
                edge_count += 1
                edges_str += f"{start} {end} {weight}\n"

        return \
f"""
Nodes: {node_str}
{edge_count} Edges:
(u, v, weight)
{edges_str}
"""

class AdjacencyMatrix(Graph):
    def __init__(self, initial_capacity: int = 16):
        """initializes a graph represented by an adjacency matrix

        Args:
            source: the flow source node
            sink: the flow sink node
            initial_capacity: the initial number of nodes to support

        """
        source = Node("s")
        sink = Node("t")
        super().__init__(source, sink)
        # this will keep track of available indices
        self._available_indices: list[int] = [i for i in range(initial_capacity)]

        # initialize the matrix to None (no edge)
        self.matrix: list[list[int | None]] = [
            [None for _ in range(initial_capacity)]
            for _ in range(initial_capacity)
        ] # mapping is: rows are u and columns are v

        # map nodes to an index
        self.indices: dict[Node, int] = {}
        self.nodes: set[Node] = set()

    @override
    def adjacent_to(self, u: Node) -> list[Node]:
        l = []

        for n in range(len(self.matrix)):
            if self.matrix[self.indices[u]][n] is not None:
                l.append(n)

        return l

    @override
    def weight(self, u: Node, v: Node) -> int:
        r = self.matrix[self.indices[u]][self.indices[v]]
        if r is not None: return r
        else: raise ValueError("unknown edge u and v")

    @override
    def add_node(self, u: Node) -> None:
        if len(self._available_indices) > 0:
            # there is a free index to take
            i = self._available_indices.pop()
        else: # make up an index and expand
            i = len(self.matrix)
            l = len(self.matrix)
            new_matrix: list[list[int | None]] = [
                [None for _ in range(l * 2)]
                for i in range(l * 2)
            ] # double the size, akin to an array list expanding

            # copy data over
            for i in range(l):
                for j in range(l):
                    new_matrix[i][j] = self.matrix[i][j]

            # make new indices
            for i in range(l): self._available_indices.append(i + l)

            self.matrix = new_matrix # finally, reassign matrix

        self.indices[u] = i
        self.nodes.add(u)

    @override
    def remove_node(self, u: Node) -> None:
        i = self.indices.pop(u)
        self._available_indices.append(i)
        self.nodes.remove(u)

    @override
    def add_edge(self, u: Node, v: Node, weight: int) -> None:
        self.matrix[self.indices[u]][self.indices[v]] = weight

    @override
    def remove_edge(self, u: Node, v: Node) -> None:
        self.matrix[self.indices[u]][self.indices[v]] = None

    @override
    def nodes(self) -> list[Node]:
        return list(self.nodes)

    @override
    def edges(self) -> list[tuple[Node, Node]]:
        l = []
        for u in self.indices.keys():
            for v in self.indices.keys():
                # index into the matrix, by getting the index of the nodes
                if self.matrix[self.indices[u]][self.indices[v]] is not None:
                    l.append((u, v))

        return l

    @override
    def __str__(self) -> str:

        # make node string
        n = ""
        for node in self.nodes:
            n += f"{str(node)}, "
        n = n.rstrip(", ")  # remove trailing ", "

        e = ""
        e_count = 0
        for u in self.indices.keys():
            for v in self.indices.keys():
                # index into the matrix, by getting the index of the nodes
                if self.matrix[self.indices[u]][self.indices[v]] is not None:
                    e_count += 1
                    e += f"{str(u)} {str(v)} {self.weight(u, v)}\n"

        s = \
f"""
Nodes: {n}
{e_count} Edges:
(u, v, weight)
{e}
"""

        return s

def generate_random(n: int, p: float,
                 min_weight: int = 1, max_weight: int = 1,
                 rand = random.Random(),
                 graph_class = AdjacencyList) -> Graph:
    """
    Creates a random graph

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
    if min_weight > max_weight: raise ValueError("min weight must be less than max weight")
    if min_weight < 1: raise ValueError("min weight must be at least 1")

    graph = graph_class()
    nodes = [ Node(f"n{i}") for i in range(n - 2) ] # create the rest of the nodes
    for node in nodes: graph.add_node(node)

    nodes.insert(0, graph.source)
    nodes.append(graph.sink)

    # the method: you can only create edges that go from low to high, but not high to low
    for i in range(n):
        for j in range(i + 1, n):
            if rand.random() <= p:
                graph.add_edge(
                    nodes[i],
                    nodes[j],
                    rand.randint(min_weight, max_weight)
                )

    return graph

def generate_mesh(n: int,
               min_weight: int = 1, max_weight: int = 1,
               aspect: float = 1,
               percent_source_edges: float = 0.25,
               percent_sink_edges: float = 0.25,
               triangulate: bool = False,
               rand = random.Random(),
               graph_class = AdjacencyList) -> Graph:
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

    g = graph_class()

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
            rand.randint(min_weight, max_weight)
        )
    for i in range(sink_edge_count): # make edges from mesh to sink
        node = outer_nodes.pop(-1)
        g.add_edge( # mesh to sink
            node,
            g.sink,
            rand.randint(min_weight, max_weight)
        )
        g.add_edge( # sink to mesh (for the DFS later on)
            g.sink,
            node,
            rand.randint(min_weight, max_weight)
        )

    for i in range(h - 1): # add forward edges along first column
        # guarantee that the next node exists to make forward edge
        if node_matrix[i + 1][0] is None: break
        weight = rand.randint(min_weight, max_weight)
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
        weight = rand.randint(min_weight, max_weight)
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
            weight = rand.randint(min_weight, max_weight)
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
            weight = rand.randint(min_weight, max_weight)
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
                weight = rand.randint(min_weight, max_weight)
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

def generate_bipartite(
        x: int, y: int,
        min_edges: int = 1, max_edges: int = 3,
        rand = random.Random(),
        graph_class = AdjacencyList) -> Graph:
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

    g = graph_class()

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
        for i in range(rand.randint(min_edges, max_edges)):
            if len(_set_y) == 0: break
            i = rand.randint(0, len(_set_y) - 1)
            _y = _set_y.pop(i)
            g.add_edge(n, _y, 1)

    # make random extra matchings to make the solution less obvious
    _set_y = list(set_y)  # a duplicate list to manipulate
    for n in set_x:
        for i in range(rand.randint(1, 3)): # 1-3 random edges out of x to y
            i = rand.randint(0, len(_set_y) - 1)
            _y = _set_y[i]
            g.add_edge(n, _y, 1)

    return g

def import_graph(content) -> Graph:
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
        graph = AdjacencyList(s, t)
        graph.add_node(s)
        graph.add_node(t)
        for n in nodes.values():
            graph.add_node(n)

        for u, v, w in edges:
            graph.add_edge(u, v, w)

        return graph

    except FileNotFoundError:
        raise FileNotFoundError("Either file does not exist or there is no `data` directory adjacent to `src`")
