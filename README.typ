#set heading(numbering: "1.a)")

#title[TCSS-543-Graphing]

#outline()

= Software
- *Python* version 3.13.15
- *OS* Linux 7.2.12-xanmod1

= Structure
- `./src` contains all of the source file for running the code.
- `./src/run.py` and `./src/main.py` are the main entry points to run.

- `./src/graphs.py` stores the graph ADT and generation functions.
- `./src/ford_fulkerson.py`, `./src/scaling_fulkerson.py`, and `./src/preflow_push.py` store the max flow algorithms
- `./src/experiment-1.py` and `./src/experiment-2.py` store the experiments

- `./data/*.txt` store all of the test cases. Most of which are from the provided test files.

- `./screenshots/*.png` store the screenshots for the command running

= Running
There are two ways to run our code: Graph Generation in @graph-generation and File Import @file-import

== Graph Generation <graph-generation>
*Command:*
```
python3 ./src/main.py
```
Then follow instructions

*Output:* @graph-generation-figure

== File Import <file-import>
*Command:*
```
python3 ./src/run.py <TEST_FILE>...
```

*Output:* @file-import-figure

= Routines
== `graph.py`

=== `Edge.remaining_capacity`
The amount of flow that can be pushed down the Edge without the flow exceeding the capacity.

=== `Graph.__init__`
Constructs a new graph with a given set of nodes.
The nodes are static once the graph is created; no nodes can be added or deleted from the graph.

`AdjacencyList.__init__` and `AdjacencyMatrix.__init__` are the implementations which
initialize each graph type independently.

=== `Graph.nodes`
Returns the set of nodes in the graph.
This will always return the same thing as the nodes in the graph are static.

`AdjacencyList.nodes` and `AdjacencyMatrix.nodes` are the implementations.

=== `Graph.__getitem__`
This is called by the subscripting syntax: `graph[u, v]`
Retrieve either:
- The edge between two nodes with `graph[from, to]` where `from` and `two` are nodes; or
- A set of edges connecting to or from a node with `graph[Node, to]` or `graph[from, Node]`,
  where `Node` is the literally passing the class `Node`.

`AdjacencyList.__getitem__` and `AdjacencyMatrix.__getitem__` are the implementations.

=== `Graph.__setitem__`
This is called by the subscripting setting syntax: `graph[from, to] = value`

Defines an edge between two nodes.

`AdjacencyList.__setitem__` and `AdjacencyMatrix.__setitem__` are the implementations.

=== `Graph.__delitem__`
This is called by the subscripting deleting syntax: `del graph[from, to]`

Deletes an edge

`AdjacencyList.__delitem__` and `AdjacencyMatrix.__delitem__` are the implementations.

=== `Graph.__contains__`
This is called by the `in` keyword: `u in graph`

Checks if a Node is in the graph.

`AdjacencyList.__contains__` and `AdjacencyMatrix.__contains__` are the implementations.

=== `generate_random`
Creates a random graph with n nodes. Edges are randomly weighted
with uniform distribution, from and including 1 up to and including
max_weight.

=== `generate_mesh`
Generates a mesh graph.

For further information on what a mesh graph is:
https://en.wikipedia.org/wiki/Lattice_graph

The mesh graphs are generated in a grid-like fashion.
Source node is connected to the mesh from the left.
Sink node is connected to the mesh from the right.

At least one node is chosen for the source and sink edges to the mesh.
If source and sink have a cumulative percentage greater than 1, source will
have priority on claiming nodes to connect to on the mesh.

=== `generate_bipartite`
Creates a bipartite graph. This has two columns of nodes, the left column all connect to the source,
the right column all connect to the sink, and there is random connections in the middle.

=== `import_graph`
Import a graph from a string. Each line represents an edge in the graph.
The lines are in the form `v u c` where `v = from node`, `u = to node`, `c = capacity`.

=== `copy_graph`
Makes a deep copy of the graph. This is used to create unique edge instances
so that we can solve the graph multiple times without regenerating it.

== `preflow-push`
=== `find_max_flow`
Compute maximum flow using FIFO preflow-push.

The input graph must initially have zero flow and nonnegative capacities.
Updates the original edges in place and returns the maximum flow value.

== `ford_folkerson`
=== `build_res_graph`
Turns a flow network into a residual graph stored as an adjacency list where each orignal edge (u, v) becaomes a forward edge holding te remaining capacity
and a rever edge holding the current flow. Each residual enrty stores [neighbor, residual capacity, index of the paired edge, original edge].

=== `DFS`
Iterative search through the residual graph for an augmenting path, only follows edges with a residual capacity of at least delta (default 1). It records a nodes
parent, the node previously taken to get here, in `path` and returns True upon reaching the sink.

=== `BFS`
Searches the residual graph level by level using a queue to ensure the shortest path os taken, and only takes edges with residual capacity of at least delta.
It fills the path in the same way as `DFS` and return True upon reaching the sink.

=== `find_max_flow`
Repeatedly asks the chosen path finder for an augmenting path, finds its bottleneck, and pushes that amount along it, lower forward residual edge and
raising backwards edges, until no path remains. It then writes the final flow back onto the original edges and returns the total flow.

== `scaling_filkerson`
=== `find_max_flow`
Starts `delta` as the largest power of 2 that is at most the biggest edge capacity and repeatedly finds and augments paths that use only edges with residual
capacity of at least delta. Decreases delta by half when no path remains and when `delta` is less than 1, the flow is sent to the edges and a total flow is returned.

= Appendix

#figure(
  image("screenshots/file-import.png"),
  caption: [Running `./src/run.py`],
) <file-import-figure>
#figure(
  image("screenshots/graph-generate.png"),
  caption: [Running `./src/main.py`, and selecting some options],
) <graph-generation-figure>
