# File Structure
The file structure of graphs is the following:

EDGE ::= node_u node_v weight
GRAPH ::= EDGE { EDGE }

# Semantics

a node may be any string, but `s` and `t` are reserved as designated markers
of the source and the sink, respectively.