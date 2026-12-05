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

class Edge:
    """
    The data stored for a single edge in the graph.
    """
    capacity: int
    flow: int

    def __init__(self, capacity, flow = 0):
        self.capacity = capacity
        self.flow = flow

    def __str__(self):
        return f"capacity: {self.capacity}, flow: {self.flow}"

from typing import Protocol

class Graph(Protocol):
    def __init__(self, edges: dict[Node, dict[Node, Edge]]):
        """
        Turns a dictionary of [Nodes] to a dictionary of (outwardly) adjacent [Node]s
        mapped to the [Edge] connecting them.

        Every graph must have a source, ["s"], and sink, ["t"], [Node].
        """
        ...

    def keys(self) -> set[Node]:
        """
        Returns the set of [Node]s.
        """
        ...

    def __getitem__(self, subscript: Node | tuple[Node, Node]) -> set[Node] | Edge:
        """
        When passed a [Node], return a set of adjacent [Node]s.
        When passed a 2-tuple of [Node]s, return the [Edge] between them, or [None] if there is no edge.
        """
        ...

    def __setitem__(self, subscript: tuple[Node, Node], value: Edge | None):
        """
        When passed a 2-tuple of [Node]s, set the [Edge] from the first [Node] to the second
        """
        ...

    def __delitem__(self, subscript: tuple[Node, Node]):
        """
        When passed a 2-tuple of [Node]s, delete the [Edge] from the first node to the second.
        """
        ...

    def incoming_to(self, node: Node) -> set[Node]:
        """
        Returns a set of the [Node]s that have an edge to this [Node]
        """
        ...

class AdjacencyList(Graph):
    """A graph represented by an adjacency list
    """

    def __init__(self, edges: dict[Node, dict[Node, Edge]]):
        if type(edges) != dict:
            return ValueError("Wrong type")
        if Node("s") not in edges:
            raise ValueError("Each graph must have a source")
        if Node("t") not in edges:
            raise ValueError("Each graph must have a source")

        for (from_node, connections) in edges.items():
            if type(edges[from_node]) != dict:
                return ValueError("Wrong connection type")

            for (to_node, edge) in edges[from_node].items():
                if type(edge) != Edge:
                    return ValueError("Wrong edge type")



        self.list = edges

    def keys(self):
        return set(self.list.keys())

    def __getitem__(self, subscript):
        if type(subscript) == Node:
            return set(self.list[subscript].keys())
        elif type(subscript) == tuple:
            fst, snd = subscript
            if snd in self.list[fst]:
                 return self.list[fst][snd]
            else:
                return None
        else:
            raise IndexError("Invalid index")

    def __setitem__(self, subscript, value):
        if type(subscript) == tuple:
            fst, snd = subscript
            self.list[fst][snd] = value
        else:
            raise IndexError(f"Invalid index {type(subscript)} {subscript}")

    def __delitem__(self, subscript):
        if type(subscript) == tuple:
            fst, snd = subscript
            del self.list[fst][snd]
        else:
            raise IndexError(f"Invalid index {type(subscript)} {subscript}")

    def incoming_to(self, target_node):
        nodes = set()
        for node in self.keys():
            if node in self.lists[target_node]:
                nodes.add(node)
        return nodes

    def __str__(self) -> str:
        # make node string
        node_str = ', '.join([str(u) for u in self.keys()])

        edge_count = 0
        edges_str = ""
        for (start, connections) in self.list.items():
            for (end, weight) in connections.items():
                edge_count += 1
                edges_str += f"{start}\t{end}\t{weight}\n"

        return \
f"""
Nodes: {node_str}
{edge_count} Edges:
(u,\tv,\tweight)
{edges_str}
"""

class AdjacencyMatrix:
    def __init__(self, edges: dict[Node, dict[Node, Edge]]):
        """initializes a graph represented by an adjacency matrix

        Args:
            edges: the initial number of nodes to support

        """
        self.node_list: list[Node] = list(edges.keys()) # stores node-to-index mapping
        self.matrix: list[Edge] = [None for _ in range(len(self.node_list)**2)]

        for from_node, connections in edges.items():
            from_idx = self.node_list.index(from_node)
            row_offset = from_idx * len(self.node_list)

            for to, edge in connections.items():
                if to not in edges:
                    raise ValueError("Node not represented in base edge dictionary")
                to_idx = self.node_list.index(to)

                if type(edge) != Edge:
                    raise ValueError("Tried to create an edge that isn't an [Edge]")

                self.matrix[row_offset + to_idx] = edge

    def keys(self):
        return set(self.node_list)

    def __getitem__(self, subscript):
        if type(subscript) == Node:
            node = subscript

            row_len = len(self.node_list)
            row_idx = self.node_list.index(node)

            adj = set()
            for idx, node in enumerate(self.matrix[row_len * row_idx:][:row_len]):
                if node:
                    adj.add(self.node_list[idx])

            return adj
        elif type(subscript) == tuple:
            fst, snd = subscript

            row_len = len(self.node_list)
            row_idx = self.node_list.index(fst)
            col_idx = self.node_list.index(snd)

            return self.matrix[row_len * row_idx + col_idx]
        else:
            raise IndexError(f"Invalid index type {type(subscript)}")

    def __setitem__(self, subscript, value):
        if type(subscript) == tuple:
            fst, snd = subscript

            row_len = len(self.node_list)
            row_idx = self.node_list.index(fst)
            col_idx = self.node_list.index(snd)

            self.matrix[row_len * row_idx + col_idx] = value
        else:
            raise IndexError(f"Invalid index")

    def __delitem__(self, subscript):
        if type(subscript) == tuple:
            fst, snd = subscript

            if type(fst) != Node:
                return IndexError(f"Invalid first index type {type(fst)}")
            if type(snd) != Node:
                return IndexError(f"Invalid second index type {type(snd)}")

            row_len = len(self.node_list)
            row_idx = self.node_list.index(fst)

            col_idx = self.node_list.index(snd)

            self.matrix[row_len * row_idx + col_idx] = None
        else:
            raise IndexError("Invalid index")

    def incoming_to(self, target_node):
        row_len = len(self.node_list)
        col_idx = self.node_list.index(target_node)

        nodes = set()
        for node in self.matrix[slice(start = col_idx, stop = row_len**2, step = row_len)]:
            if node:
                nodes.add(node)
        return nodes

    def __str__(self) -> str:
        # make node string
        node_text = ', '.join(self.node_list)

        edge_text = ''
        edge_count = 0
        row_len = len(self.node_list)
        for from_idx, from_node in enumerate(self.node_list):
            for to_idx, to in enumerate(self.node_list):
                edge = self.matrix[row_len * from_idx + to_idx]
                # index into the matrix, by getting the index of the nodes
                if edge is not None:
                    edge_count += 1
                    edge_text += f"{str(from_node)}\t{str(from_node)}\t{edge}\n"

        return \
f"""
Nodes: {node_text}
{edge_count} Edges:
(u,\tv,\tweight)
{edge_text}
"""

def generate_random(n: int, p: float,
                 min_weight: int = 1, max_weight: int = 1,
                 rand = random.Random(),
                 graph_class: type[Graph] = AdjacencyList) -> Graph:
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
        graph_class: the graph class to use

    Raises:
        ValueError
    """

    if n < 2: raise ValueError('n must be at least 2')
    if min_weight > max_weight: raise ValueError("min weight must be less than max weight")
    if min_weight < 1: raise ValueError("min weight must be at least 1")

    edges = dict()
    nodes = [Node("s")] + [ Node(f"n{i}") for i in range(n - 2) ] + [Node("t")]

    for node in nodes:
        edges[node] = dict()

    # the method: you can only create edges that go from low to high, but not high to low
    for i in range(n):
        for j in range(i + 1, n):
            if rand.random() <= p:
                edges[nodes[i]][nodes[j]] = Edge(rand.randint(min_weight, max_weight))

    return graph_class(edges)

def generate_mesh(n: int,
               min_weight: int = 1,
               max_weight: int = 1,
               aspect: float = 1,
               percent_source_edges: float = 0.25,
               percent_sink_edges: float = 0.25,
               triangulate: bool = False,
               rand = random.Random(),
               graph_class: type[Graph] = AdjacencyList) -> Graph:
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
        graph_class: the graph class to use

    Returns:
        a mesh graph with n nodes in the mesh
    """

    if n < 3: raise ValueError('mesh graph must contain at least 3 nodes')
    if (
        not (0 < percent_source_edges < 1)
        and not (0 < percent_sink_edges < 1)
    ): raise ValueError('percentages must be between 0 and 1')

    # find dimensions of a grid fitting n nodes
    w = math.ceil(math.sqrt(n * aspect)) # see: w * h = n, where w * 1/aspect = h
    h = math.ceil(w * 1/aspect)

    # create a grid to operate on
    node_matrix: list[list[Node]] = [
        [None for _ in range(w)]  # width
        for _ in range(h)  # height
    ]

    # create the nodes in the grid
    for i in range(n):
        node = Node(f'n_{i}')
        node_matrix[math.floor(i / w)][i % w] = node
        # this will pack the nodes such that eventually the last-filled row
        # leads with at most 1 Node and ends with at least 0 None entries

    edges = dict()

    source = Node('s');     sink = Node('t')
    edges[source] = dict(); edges[sink] = dict()

    for edge in [edge for row in node_matrix for edge in row]:
        edges[edge] = dict()

    if None in edges:
        del edges[None]

    graph = graph_class(edges)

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
        graph[source, outer_nodes.pop(0)] = Edge(rand.randint(min_weight, max_weight))

    for i in range(sink_edge_count): # make edges from mesh to sink
        node = outer_nodes.pop(-1)
        graph[node, sink] = Edge(rand.randint(min_weight, max_weight))
        graph[sink, node] = Edge(rand.randint(min_weight, max_weight))

    for i in range(h - 1): # add forward edges along first column
        # guarantee that the next node exists to make forward edge
        if node_matrix[i + 1][0] is None: break
        weight = rand.randint(min_weight, max_weight)

        graph[node_matrix[i][0], node_matrix[i+1][0]] = Edge(weight)
        graph[node_matrix[i + 1][0], node_matrix[i][0]] = Edge(weight)
    for j in range(w - 1): # add edges along first row
        # guarantee that the next node exists to make forward edge
        if node_matrix[0][j + 1] is None: break
        weight = rand.randint(min_weight, max_weight)

        graph[node_matrix[0][j], node_matrix[0][j+1]] = Edge(weight)
        graph[node_matrix[0][j + 1], node_matrix[0][j]] = Edge(weight)

    # add edges laterally, left and up edges
    for i in range(1, h):
        for j in range(1, w):
            if node_matrix[i][j] is None: break # guarantee node exists
            # edge up
            weight = rand.randint(min_weight, max_weight)
            # noinspection PyTypeChecker
            graph[node_matrix[i-1][j], node_matrix[i][j]] = Edge(weight)
            # noinspection PyTypeChecker
            graph[node_matrix[i][j], node_matrix[i-1][j]] = Edge(weight)
            # edge left
            weight = rand.randint(min_weight, max_weight)
            # noinspection PyTypeChecker
            graph[node_matrix[i][j-1], node_matrix[i][j]] = Edge(weight)
            # noinspection PyTypeChecker
            graph[node_matrix[i][j], node_matrix[i][j-1]] = Edge(weight)

    if triangulate:
        # add triangles to the mesh
        for r in range(1, h):
            for c in range(1, w):
                if node_matrix[r][c] is None: break
                # add diagonal edge to triangulate
                weight = rand.randint(min_weight, max_weight)
                # noinspection PyTypeChecker
                graph[node_matrix[r][c], node_matrix[r - 1][c - 1]] = Edge(weight)
                # noinspection PyTypeChecker
                graph[node_matrix[r - 1][c - 1], node_matrix[r][c]] = Edge(weight)

    # trim backward edges to remove cycles using depth-first-search
    # in both directions, from source and from sink
    dfs_list = graph[source]
    dfs_list_reverse = graph[sink]
    for u in dfs_list_reverse:
        del graph[sink, u]
    visited = {source, sink} # don't add these when found
    while len(dfs_list) + len(dfs_list_reverse) > 0:
        # remove backwards edges towards source
        for _ in range(len(dfs_list)):
            u = dfs_list.pop()
            visited.add(u)
            v_list = graph[u]
            for v in v_list:
                if v in visited: continue # node has a forward edge, skip
                del graph[v, u] # remove backward edge
                if (v not in visited
                    and v not in dfs_list
                    and v not in dfs_list_reverse
                ): dfs_list.add(v)
        for _ in range(len(dfs_list_reverse)):
            v = dfs_list_reverse.pop()
            visited.add(v)
            u_list = graph[v]
            for u in u_list:
                if u in visited: continue # node has a forward edge, skip
                del graph[v, u] # remove backward edge
                if (u not in visited
                    and u not in dfs_list_reverse
                    and u not in dfs_list
                ): dfs_list_reverse.add(u)

    return graph

def generate_bipartite(
        x: int, y: int,
        min_edges: int = 1, max_edges: int = 3,
        rand = random.Random(),
        graph_class: type[Graph] = AdjacencyList) -> Graph:
    """Creates a bipartite graph

    Args:
        x: number of nodes in the left of the bipartite graph
        y: number of nodes in the right of the bipartite graph
        min_edges: minimum number of edges required per node in x to y
        max_edges: the maximum number of edges per node in x to y
        graph_class: the graph class to use

    Raises:
        ValueError: if x, y < 1, for there must be at least one matching

    Returns:
        A solvable bipartite graph
    """
    if x < 1 or y < 1: raise ValueError('there must be enough nodes to make at least one stable matching')
    if max_edges < min_edges: raise ValueError('illegal condition: max edges < min edges')
    if min_edges < 0: raise ValueError('illegal condition: min edges < 0')

    s = Node("s")
    t = Node("t")
    edges = {s: dict(), t: dict()}
    set_x = {Node(f"nx{i}") for i in range(x)}
    set_y = {Node(f"ny{x + i}") for i in range(y)}

    # add to graph
    for n in set_x:
        if n not in edges:
            edges[n] = dict()
        edges[s][n] = Edge(1)
    for n in set_y:
        if n not in edges:
            edges[n] = dict()
        edges[n][t] = Edge(1)

    # guarantee some matchings
    _set_y = list(set_y) # a duplicate list to manipulate
    for n in set_x:
        if len(_set_y) == 0: break
        for i in range(rand.randint(min_edges, max_edges)):
            if len(_set_y) == 0: break
            i = rand.randint(0, len(_set_y) - 1)
            _y = _set_y.pop(i)
            edges[n][_y] = Edge(1)

    # make random extra matchings to make the solution less obvious
    _set_y = list(set_y)  # a duplicate list to manipulate
    for n in set_x:
        for i in range(rand.randint(1, 3)): # 1-3 random edges out of x to y
            i = rand.randint(0, len(_set_y) - 1)
            _y = _set_y[i]
            edges[n][_y] = Edge(1)

    return graph_class(edges)

def import_graph(
        content: str,
        graph_class: type[Graph] = AdjacencyList) -> Graph:
    """Creates a graph from an existing file

    The file name is read relative to the directory where src exists.

    Args:
        content: file content
        graph_class: the graph class to use

    Raises:
        FileNotFoundError: if the file could not be found
    """

    edges = dict()

    for line in content.strip().split("\n"):
        # node_u node_v weight
        # extract all node and edge information
        u, v, w = line.split()
        k = edges.keys()
        if u not in k:
            edges[u] = dict()
        if v not in k:
            edges[v] = dict()

        edges[u][v] = Edge(int(w))

    return graph_class(edges)
