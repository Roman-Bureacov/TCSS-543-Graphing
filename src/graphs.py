"""Code for the generic graph data structure.

The purpose of this code is to create working code for graphs.
Contained is an abstract class for graphs, alongside a concrete
implementation being that of an adjacency list and an
adjacency matrix.

notation is: edges are (u, v) where an edge goes from u to v

"""

import copy
import math
import random
from dataclasses import dataclass
from typing import Protocol, override, overload


@dataclass
class Metrics:
    """
    Stores a variety of metrics about the graph operations
    """
    path_searches: int = 0
    """Total number of augmenting path search attempts"""
    successful_path_searches: int = 0
    """ONLY for ford-fulkerson and scaling-fulkerson"""
    edge_examinations: int = 0
    """Number of edges examined during path searches"""

    edge_lookups: int = 0
    """Number of times any edge is queried"""
    node_edges_out_lookups: int = 0
    """Edge out lookups"""
    node_edges_in_lookups: int = 0
    """Edge in lookups"""
    edge_modifications: int = 0
    """Times an edge was changed (flow changed, etc.)"""
    edge_creations: int = 0
    """Times an edge was created"""
    edge_deletions: int = 0
    """Times an edge was deleted"""

    def __str__(self):
        return \
f"""
path_searches: {self.path_searches}
successful_path_searches: {self.successful_path_searches}
edge_examinations: {self.edge_examinations}
edge_lookups: {self.edge_lookups}
node_edges_out_lookups: {self.node_edges_out_lookups}
node_edges_in_lookups: {self.node_edges_in_lookups}
edge_modifications: {self.edge_modifications}
edge_creations: {self.edge_creations}
edge_deletions: {self.edge_deletions}
"""

class Node:
    """
    A node class which treats the [Node] like a [str]
    in almost always. We use this instead of just [str]
    so that it can store additional fields--if desired.

    overloads the following operators:
    `<`, `<=`, `>`, `>=`, `==`, `!=`

    Provides support for hashing, string, and repr.

    """
    name: str

    def __init__(self, name: str):
        self.name = name

    def __repr__(self):
        return self.name
    def __str__(self):
        return self.name
    def __hash__(self):
        return self.name.__hash__()

    def __lt__(self, other):
        return self.name < other.name
    def __le__(self, other):
        return self.name <= other.name
    def __eq__(self, other):
        return type(other) == Node and self.name == other.name
    def __ne__(self, other):
        return self.name != other.name
    def __ge__(self, other):
        return self.name >= other.name
    def __gt__(self, other):
        return self.name > other.name

class Edge:
    """The data object for a single edge in the graph.

    Attributes:
        capacity: the capacity of the flow on this edge
        flow: the current flow over this edge
    """
    capacity: int
    flow: int

    def __init__(self, capacity, flow = 0):
        """Creates an edge data object"""
        self.capacity = capacity
        self.flow = flow

    def remaining_capacity(self) -> int:
        """The remaining capacity over this edge.

        Returns:
            the remaining capacity
        """
        return self.capacity - self.flow

    def valid(self) -> bool:
        """Check if the flow over this edge is in bounds.

        Returns:
            if the flow over this edge is within 0 and the capacity of this edge.
        """
        return self.capacity >= self.flow >= 0

    def __str__(self):
        return f"capacity: {self.capacity}, flow: {self.flow}"

class Graph(Protocol):
    """
    The interface all [Graph] classes must fulfill,
    and a few helper functions for any graph.

    Each graph must have a fixed set of edges.

    Attributes:
        source: the source node this graph
        sink: the sink node in this graph
        metrics: the metrics on this graph
    """

    source: Node
    sink: Node
    metrics: Metrics

    def __init__(self, nodes: set[Node]):
        """
        Creates a graph with a given, fixed set of [Node]s

        Args:
            nodes: the set of nodes to instantiate with
        """
        ...

    def nodes(self) -> set[Node]:
        """The set of Nodes in this graph

        Returns:
            A set of Nodes in the graph.
        """
        ...

    @overload
    def __getitem__(self, subscript: tuple[Node, type[Node]]) -> set[Node]: ...

    @overload
    def __getitem__(self, subscript: tuple[type[Node], Node]) -> set[Node]: ...

    @overload
    def __getitem__(self, subscript: tuple[Node, Node]) -> Edge: ...

    def __getitem__(self,
                    subscript: tuple[Node, Node]
                    | tuple[Node, type[Node]]
                    | tuple[type[Node], Node]
                    ) -> set[Node] | Edge:
        """Retrieve either the edge between two nodes or a set of edges connecting to or from a node

        Args:
            subscript: a 2-tuple of either two nodes, class name `Node` and a node, or a node and class name `Node`

        Examples:

            Given that `u` and `v` are Node objects in memory and `some_graph` is of type `Graph(Protocol)`::

                some_graph[u, v] // returns the Edge from u to v.
                some_graph[u, Node] // returns a set of Node that have edges from u.
                some_graph[Node, v] // returns a set of Node that have edges to v.

        Returns:
            * the Edge from the first argument node to the second argument node,
                given the first input item was a node and the second input item was a node
            * the set of edges going out of the first argument node,
                given the first argument was a node and the second argument was the class name `Node`
            * the set of edges going into the second argument node,
                given the first argument was the class name `Node` and the second argument was a node
        """
        ...

    def __setitem__(self, subscript: tuple[Node, Node], value: Edge | None):
        """Defines an edge for two nodes

        Args:
            subscript: a 2-tuple of two nodes
            value: the edge to set, or declare no edge if `None`

        Returns:
            Returns `None` if there is no edge between the two nodes in the tuple
        """
        ...

    def __delitem__(self, subscript: tuple[Node, Node]):
        """Removes the Edge between two edges

        Args:
            subscript: a two-tuple of nodes

        Examples:
            let `u` and `v` be `Node` objects in memory and `some_graph` be an instance of `Graph(Protocol)`::

                del graph[u, v] // deletes the Edge between u and v
        """
        ...

    def __contains__(self, item: Node) -> bool:
        """Returns if the node exists in this graph

        Args:
            item: a Node to query

        Returns:
            if the node exists in this graph

        """
        ...

class AdjacencyList(Graph):
    """A graph represented by an adjacency list
    """

    def __init__(self, edges: set[Node]):
        self.metrics = Metrics()
        self.source = self.sink = None
        self.list = dict()
        for node in edges:
            if node.name == 's':
                self.source = node
            elif node.name == 't':
                self.sink = node

            self.list[node] = dict()

        if not self.source:
            raise ValueError("No source provided")
        if not self.sink:
            raise ValueError("No sink provided")

    @override
    def nodes(self):
        return set(self.list.keys())

    @override
    def __getitem__(self, subscript):
        if type(subscript) != tuple or len(subscript) != 2:
            raise IndexError(f"Invalid index {type(subscript)} {subscript}")

        fst, snd = subscript
        if type(fst) != Node and fst is not Node:
            raise IndexError(f"First tuple element is not a Node! {type(fst)} {subscript}")
        if type(snd) != Node and snd is not Node:
            raise IndexError(f"Second tuple element is not a Node! {type(snd)} {subscript}")


        # graph[u, Node]
        if type(fst) is Node and snd is Node:
            self.metrics.node_edges_out_lookups += 1
            return set(self.list[fst])

        # graph[Node, v]
        elif fst is Node and type(snd) is Node:
            self.metrics.node_edges_in_lookups += 1
            nodes = set()
            for node in self.nodes():
                if snd in self.list[node]:
                    nodes.add(node)
            return nodes

        # graph[u, v]
        elif type(fst) is Node and type(snd) is Node:
            self.metrics.edge_lookups += 1
            if snd in self.list[fst]:
                return self.list[fst][snd]
            else: return None
        else:
            raise IndexError(f"Invalid index {type(subscript)} {subscript}")

    @override
    def __setitem__(self, subscript, value):
        if type(subscript) == tuple and len(subscript) == 2:
            fst, snd = subscript
            if type(fst) != Node:
                raise IndexError(f"First tuple element is not a Node! {type(fst)} {subscript}")
            if type(snd) != Node:
                raise IndexError(f"Second tuple element is not a Node! {type(snd)} {subscript}")

            if fst == snd:
                raise IndexError(f"No self edges allowed!")


            if snd in self.list[fst] and value:
                # Edit edge
                self.metrics.edge_modifications += 1
                self.list[fst][snd] = value
            elif snd in self.list[fst] and not value:
                # delete the edge instead of setting to None
                self.metrics.edge_deletions += 1
                del self.list[fst][snd]
            elif value:
                # create the edge
                self.metrics.edge_creations += 1
                self.list[fst][snd] = value
            else:
                pass # No edge before; no edge now
        else:
            raise IndexError(f"Invalid index {type(subscript)} {subscript}")

    @override
    def __delitem__(self, subscript):
        if type(subscript) == tuple and len(subscript) == 2:
            fst, snd = subscript
            if type(fst) != Node:
                raise IndexError(f"First tuple element is not a Node! {type(fst)} {subscript}")
            if type(snd) != Node:
                raise IndexError(f"Second tuple element is not a Node! {type(snd)} {subscript}")

            self.metrics.edge_deletions += 1
            del self.list[fst][snd]
        else:
            raise IndexError(f"Invalid index {type(subscript)} {subscript}")

    @override
    def __contains__(self, item: Node):
        return item in self.list

    @override
    def __str__(self) -> str:
        # make node string
        nodes = [u.name for u in self.nodes()]
        nodes.sort()
        node_str = ', '.join(nodes)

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

class AdjacencyMatrix(Graph):
    """
    A graph represented by an adjacency matrix

    Note: This implementation is rather slow.
    """
    def __init__(self, node: set[Node]):
        """initializes a graph represented by an adjacency matrix

        Args:
            node: the set of nodes to support

        """
        self.metrics = Metrics()
        # this is just for init
        # noinspection PyTypeChecker
        self.source = self.sink = None
        self.node_list: list[Node] = list(node) # stores node-to-index mapping
        self.node_list.sort()
        self.node_index = {node: i for i, node in enumerate(self.node_list)}

        # this is just init
        # noinspection PyTypeChecker
        self.matrix: list[Edge] = [None for _ in range(len(self.node_list)**2)]

        for node in self.node_list:
            if node.name == 's':
                self.source = node
            elif node.name == 't':
                self.sink = node

        if not self.source:
            raise ValueError("No source provided")
        if not self.sink:
            raise ValueError("No sink provided")

    @override
    def nodes(self):
        return set(self.node_list)

    @override
    def __getitem__(self, subscript):
        if type(subscript) != tuple or len(subscript) != 2:
            raise IndexError(f"Invalid index {type(subscript)} {subscript}")

        fst, snd = subscript
        if type(fst) != Node and fst is not Node:
            raise IndexError(f"First tuple element is not a Node! {type(fst)} {subscript}")
        if type(snd) != Node and snd is not Node:
            raise IndexError(f"Second tuple element is not a Node! {type(snd)} {subscript}")

        row_len = len(self.node_list)

        # graph[u, Node]
        if type(fst) is Node and snd is Node:
            self.metrics.node_edges_out_lookups += 1
            row_idx = self.node_index[fst]

            sets = zip(self.node_list,
                       self.matrix[row_len * row_idx:row_len * (row_idx + 1)],
                       strict=True)

            nodes = set()
            for (node, edge) in sets:
                if edge: nodes.add(node)
            return nodes

        # graph[Node, v]
        elif fst is Node and type(snd) is Node:
            self.metrics.node_edges_in_lookups += 1
            col_idx = self.node_index[snd]

            sets = zip(self.node_list,
                       self.matrix[slice(col_idx, row_len**2, row_len)],
                       strict=True)

            nodes = set()
            for (node, edge) in sets:
                if edge: nodes.add(node)
            return nodes

        # graph[u, v]
        elif type(fst) is Node and type(snd) is Node:
            self.metrics.edge_lookups += 1
            row_idx = self.node_index[fst]
            col_idx = self.node_index[snd]

            return self.matrix[row_len * row_idx + col_idx]

        # otherwise: error
        else:
            raise IndexError(f"Invalid index {type(subscript)} {subscript}")

    @override
    def __setitem__(self, subscript, value):
        if type(subscript) == tuple and len(subscript) == 2:
            fst, snd = subscript
            if type(fst) != Node:
                raise IndexError(f"First tuple element is not a Node! {type(fst)} {subscript}")
            if type(snd) != Node:
                raise IndexError(f"Second tuple element is not a Node! {type(snd)} {subscript}")

            row_len: int = len(self.node_list)
            row_idx: int = self.node_index[fst]
            col_idx: int = self.node_index[snd]

            old = self.matrix[row_len * row_idx + col_idx]

            if old and value:
                # Edit edge
                self.metrics.edge_modifications += 1
            elif old and not value:
                # delete the edge instead of setting to None
                self.metrics.edge_deletions += 1
            elif not old and value:
                self.metrics.edge_creations += 1
            else:
                pass # not edge before; no edge now

            self.matrix[row_len * row_idx + col_idx] = value
        else:
            raise IndexError(f"Invalid index")

    @override
    def __delitem__(self, subscript):
        if type(subscript) == tuple and len(subscript) == 2:
            fst, snd = subscript
            if type(fst) != Node:
                raise IndexError(f"First tuple element is not a Node! {type(fst)} {subscript}")
            if type(snd) != Node:
                raise IndexError(f"Second tuple element is not a Node! {type(snd)} {subscript}")

            row_len: int = len(self.node_list)
            row_idx: int = self.node_index[fst]
            col_idx: int = self.node_index[snd]

            self.metrics.edge_deletions += 1
            self.matrix[row_len * row_idx + col_idx] = None
        else:
            raise IndexError("Invalid index")

    @override
    def __contains__(self, item: Node):
        return item in self.node_list

    @override
    def __str__(self) -> str:
        # make node string
        node_text = ', '.join(node.name for node in self.node_list)

        edge_text = ''
        edge_count = 0
        row_len = len(self.node_list)
        for from_idx, from_node in enumerate(self.node_list):
            for to_idx, to_node in enumerate(self.node_list):
                edge = self.matrix[row_len * from_idx + to_idx]
                # index into the matrix, by getting the index of the nodes
                if edge is not None:
                    edge_count += 1
                    edge_text += f"{str(from_node)}\t{str(to_node)}\t{edge}\n"

        return \
f"""
Nodes: {node_text}
{edge_count} Edges:
(u,\tv,\tweight)
{edge_text}
"""

def generate_random(n: int,
                    p: float,
                    min_weight: int = 1,
                    max_weight: int = 1,
                    rand: random.Random = random.Random(),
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
        rand: the random device to use
        graph_class: the graph class to use

    Raises:
        ValueError
    """

    if n < 2: raise ValueError('n must be at least 2')
    if min_weight > max_weight: raise ValueError("min weight must be less than max weight")
    if min_weight < 1: raise ValueError("min weight must be at least 1")

    nodes = [Node("s")] + [ Node(f"n{i}") for i in range(n - 2) ] + [Node("t")]
    graph = graph_class(set(nodes))

    # the method: you can only create edges that go from low to high, but not high to low
    for i in range(n):
        for j in range(i + 1, n):
            if rand.random() <= p:
                graph[nodes[i], nodes[j]] = Edge(rand.randint(min_weight, max_weight))

    return graph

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

    source = Node('s')
    # create a grid to operate on
    node_matrix: list[list[Node]] = [
        [None for j in range(1,w+1)]  # width
        for i in range(1,h+1)  # height
    ]
    sink = Node('t')

    # create the nodes in the grid
    for i in range(n):
        x = math.floor(i / w)
        y = i % w
        node_matrix[x][y] = Node(f'n{x}x{y}')

    graph = graph_class([source] + [node for row in node_matrix for node in row if node] + [sink])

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
    max_graph = len(outer_nodes)
    source_edge_count = int(
        min( # source may at most claim n - 1 graph
            max(math.ceil(percent_source_edges * max_graph), 1),
            max_graph - 1
        )
    )
    sink_edge_count = int(
        min( # sink may have at least 1 edge
            max(math.ceil(percent_sink_edges * max_graph), 1),
            max_graph - source_edge_count
        )
    )

    for i in range(source_edge_count): # make graph from source to mesh
        graph[source, outer_nodes.pop(0)] = Edge(rand.randint(min_weight, max_weight))

    for i in range(sink_edge_count): # make graph from mesh to sink
        node = outer_nodes.pop(-1)
        graph[node, sink] = Edge(rand.randint(min_weight, max_weight))
        graph[sink, node] = Edge(rand.randint(min_weight, max_weight))

    for i in range(h - 1): # add forward graph along first column
        # guarantee that the next node exists to make forward edge
        if node_matrix[i + 1][0] is None: break
        weight = rand.randint(min_weight, max_weight)

        graph[node_matrix[i][0], node_matrix[i+1][0]] = Edge(weight)
        graph[node_matrix[i + 1][0], node_matrix[i][0]] = Edge(weight)
    for j in range(w - 1): # add graph along first row
        # guarantee that the next node exists to make forward edge
        if node_matrix[0][j + 1] is None: break
        weight = rand.randint(min_weight, max_weight)

        graph[node_matrix[0][j], node_matrix[0][j+1]] = Edge(weight)
        graph[node_matrix[0][j + 1], node_matrix[0][j]] = Edge(weight)

    # add graph laterally, left and up graph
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

    # trim backward graph to remove cycles using depth-first-search
    # in both directions, from source and from sink

    dfs_list         = graph[source, Node]
    dfs_list_reverse = graph[sink, Node]

    for u in dfs_list_reverse:
        del graph[sink, u]
    visited = {source, sink} # don't add these when found
    while len(dfs_list) + len(dfs_list_reverse) > 0:
        # remove backwards graph towards source
        for _ in range(len(dfs_list)):
            u = dfs_list.pop()
            visited.add(u)
            v_list = graph[u, Node]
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
            u_list = graph[v, Node]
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

    source = Node('s')
    sink = Node('t')
    set_x = {Node(f"nx{i}") for i in range(x)}
    set_y = {Node(f"ny{x + i}") for i in range(y)}

    nodes = set_x | set_y | {source, sink}
    graph = graph_class(nodes)

    # add to graph
    for n in set_x:
        graph[source, n] = Edge(1)
    for n in set_y:
        graph[n, sink] = Edge(1)

    # guarantee some matchings
    _set_y = list(set_y) # a duplicate list to manipulate
    for n in set_x:
        if len(_set_y) == 0: break
        for i in range(rand.randint(min_edges, max_edges)):
            if len(_set_y) == 0: break
            i = rand.randint(0, len(_set_y) - 1)
            _y = _set_y.pop(i)
            graph[n, _y] = Edge(1)

    # make random extra matchings to make the solution less obvious
    _set_y = list(set_y)  # a duplicate list to manipulate
    for n in set_x:
        for i in range(rand.randint(1, 3)): # 1-3 random edges out of x to y
            i = rand.randint(0, len(_set_y) - 1)
            _y = _set_y[i]
            graph[n, _y] = Edge(1)

    return graph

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

    nodes = set()

    for line in content.strip().split("\n"):
        u, v, w = line.split()
        nodes.add(Node(u))
        nodes.add(Node(v))

    graph = graph_class(nodes)

    for line in content.strip().split("\n"):
        # node_u node_v weight
        # extract all node and edge information
        u, v, w = line.split()
        graph[Node(u), Node(v)] = Edge(int(w))

    return graph

def copy_graph(graph: Graph, output_class: type[Graph] = AdjacencyList) -> Graph:
    """Duplicates a graph

    Args:
        graph: the graph to be duplicated
        output_class: the type of the output graph

    Returns:
        a copy of the original graph
    """
    graph = output_class(graph.nodes())

    for from_node in graph.nodes():
        for to_node in graph.nodes():
            edge = graph[from_node, to_node]
            if edge:
                # noinspection PyTypeChecker
                graph[from_node, to_node] = copy.deepcopy(edge)

    return graph

def verify(graph: Graph, value: int):
    """Independent flow certificate: feasibility and residual min-cut.

    Args:
        graph: the graph to be verified
        value: the expected value of flow

    Raises:
        AssertionError: if graph has invalid flow or there is still a possible augmenting path remaining
    """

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
        expected = -value if u == graph.source else (value if u == graph.sink else 0)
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

