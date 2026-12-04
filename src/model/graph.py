"""Code for the generic graph data structure.

The purpose of this code is to create working code for graphs.
Contained is an abstract class for graphs, alongside a concrete
implementation being that of an adjacency list and an
adjacency matrix.

notation is: edges are (u, v) where an edge goes from u to v

"""

from abc import abstractmethod, ABC
from typing import override

class Node:
    """Basic representation of a node in a graph"""
    def __init__(self, name):
        self.name = name

    def __str__(self):
        return self.name
class Edge:
    def __init__(self, u: Node, v: Node, capacity: int):
        self.u = u
        self.v = v
        self.capacity = capacity
        self.flow = 0
class Graphh:

    def __init__(self):
        self.adj: dict[Node, list[Edge]] = {}

    def add_edge(self, u: Node, v: Node, capacity: int):
        if u not in self.adj:
            self.adj[u] = []

        if v not in self.adj:
            self.adj[v] = []

        edge = Edge(u, v, capacity)

        # Both nodes reference the same Edge object.
        self.adj[u].append(edge)

        if u != v:
            self.adj[v].append(edge)

    def add_edge_txt(self, text: str): #<from-node>TAB<to-node>TAB<capacity>
        u, v, capacity = text.strip().split("\t")

        # Reuse existing Node objects.
        nodes = {node.name: node for node in self.adj}

        if u not in nodes:
            nodes[u] = Node(u)

        if v not in nodes:
            nodes[v] = Node(v)

        self.add_edge(nodes[u], nodes[v], int(capacity))
    #def import_from_file(self, filename: str):
 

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
        
    ##TODO
    @abstractmethod
    def incoming_to(self, u: Node) -> list[Node]:
        """Return all nodes v with an original edge (v, u).
        adjacent_to only returns nodes with a forward edge (u, v).
        this method is needed for the backward edges in the residual graph.
        """
        raise NotImplementedError

    ##TODO
    @abstractmethod
    def get_flow(self, u: Node, v: Node) -> int:
        """Return the current flow on the directed edge (u, v)."""
        raise NotImplementedError

    ##TODO
    @abstractmethod
    def set_flow(self, u: Node, v: Node, flow: int) -> None:
        """Set the current flow on the directed edge (u, v)."""
        raise NotImplementedError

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


class GraphAdjacencyList(Graph):
    """A graph represented by an adjacency list
    """

    def __init__(self, source: Node, sink: Node):
        super().__init__(source, sink)
        self.nodes: set[Node] = set() # nodes are held in a set
        self._edges: dict[Node, set[Node]] = {} # nodes mapped to other nodes they point to
        self.weights: dict[tuple[Node, Node], int] = {} # a lookup dictionary for edges

        self.nodes.add(source)
        self.nodes.add(sink)

    @override
    def adjacent_to(self, u: Node) -> list[Node]:
        return list(self._edges[u])

    @override
    def weight(self, u: Node, v: Node) -> int:
        return self.weights[(u, v)]

    @override
    def add_node(self, u: Node) -> None:
        self.nodes.add(u)
        self._edges[u] = set()

    @override
    def remove_node(self, u: Node) -> None:
        # remove all edges from nodes to this node
        for v in self._edges.keys():
            if u in self._edges[v]:
                self._edges[v].remove(u)
                self.weights.pop((v, u))
        # remove this node from adjacency list
        for v in self._edges[u]:
            self.weights.pop((u, v))
        self._edges.pop(u)
        # remove this node from nodes list
        self.nodes.remove(u)

    @override
    def add_edge(self, u: Node, v: Node, weight: int) -> None:
        k = self._edges.keys()
        if u not in k: raise ValueError(f"\"{u}\" is not a node in the graph")
        if v not in k: raise ValueError(f"\"{v}\" is not a node in the graph")
        e = (u, v)
        self._edges[u].add(v)
        self.weights[e] = weight

    @override
    def remove_edge(self, u: Node, v: Node):
        e = (u, v)
        self._edges[u].remove(v)
        self.weights.pop(e)

    @override
    def nodes(self) -> list[Node]:
        return list(self.nodes)

    @override
    def edges(self) -> list[tuple[Node, Node]]:
        r = []
        for (u, edges) in self._edges.items():
            for v in edges:
                r.append((u, v))
        return r

    @override
    def __str__(self) -> str:
        # make node string
        n = ""
        for node in self.nodes:
            n += f"{str(node)}, "
        n = n.rstrip(", ") # remove trailing ", "

        e = ""
        e_count = 0
        for u in self._edges.keys():
            for v in self._edges[u]:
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

class GraphAdjacencyMatrix(Graph):
    def __init__(self, source: Node, sink: Node, initial_capacity: int = 16):
        """initializes a graph represented by an adjacency matrix

        Args:
            source: the flow source node
            sink: the flow sink node
            initial_capacity: the initial number of nodes to support

        """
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