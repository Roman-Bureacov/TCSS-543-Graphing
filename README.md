# TCSS-543-Graphing
Project repository for TCSS 543 final project, the one about graphs

## Software
*Python* version 3.13.15
*OS* Linux 7.2.12-xanmod1

## Structure
`./src` contains all of the source file for running the code.
`./src/run.py` and `./src/main.py` are the main entry points to run.

`./src/graphs.py` stores the graph ADT and generation functions.
`./src/ford_fulkerson.py`, `./src/scaling_fulkerson.py`, and `./src/preflow_push.py` store the max flow algorithms
`./src/experiment-1.py` and `./src/experiment-2.py` store the experiments

`./data/*.txt` store all of the test cases. Most of which are from the provided test files.

## Running
There are two ways to run our code: [Graph Generation](#Graph-Generation) and [Input Files](#Input-Files)

### Graph Generation
*Command:*
```
python3 ./src/main.py
```
Then follow instructions

*Example:*
```
> python3 ./src/main.py

Types: import, bipartite, random, mesh
Select graph generation method: random

=== Generation Options
number of nodes: 10
edge probability: 0.75
minimum edge weight: 1
maximum edge weight: 100

=== Graph

Nodes: n0, n1, n2, n3, n4, n5, n6, n7, s, t
29 Edges:
(u,	v,	weight)
n1	n2	capacity: 88, flow: 0
n1	n5	capacity: 91, flow: 0
n1	n7	capacity: 42, flow: 0
n1	t	capacity: 10, flow: 0
n0	n2	capacity: 66, flow: 0
n0	n3	capacity: 38, flow: 0
n0	n4	capacity: 70, flow: 0
n0	n6	capacity: 23, flow: 0
n0	n7	capacity: 18, flow: 0
n0	t	capacity: 87, flow: 0
n4	n6	capacity: 57, flow: 0
n4	n7	capacity: 50, flow: 0
n4	t	capacity: 57, flow: 0
n5	n6	capacity: 57, flow: 0
n5	t	capacity: 88, flow: 0
s	n0	capacity: 91, flow: 0
s	n1	capacity: 31, flow: 0
s	n3	capacity: 12, flow: 0
s	n4	capacity: 2, flow: 0
s	n6	capacity: 99, flow: 0
n6	n7	capacity: 27, flow: 0
n2	n4	capacity: 83, flow: 0
n2	n6	capacity: 57, flow: 0
n2	n7	capacity: 90, flow: 0
n3	n4	capacity: 55, flow: 0
n3	n5	capacity: 99, flow: 0
n3	n6	capacity: 72, flow: 0
n3	n7	capacity: 27, flow: 0
n3	t	capacity: 6, flow: 0


=== Results
      list ->  scaling fulkerson -> max flow: 136 runtime: 0.2563 ms
      list ->     ford fulkerson -> max flow: 136 runtime: 0.1493 ms
      list ->       preflow-push -> max flow: 136 runtime: 0.4852 ms
    matrix ->  scaling fulkerson -> max flow: 136 runtime: 0.2035 ms
    matrix ->     ford fulkerson -> max flow: 136 runtime: 0.1500 ms
    matrix ->       preflow-push -> max flow: 136 runtime: 0.3614 ms
```

### Input Files
*Command:*
```
python3 ./src/run.py <TEST_FILE>...
```

*Example:*
```
> python3 ./src/run.py ./data/*

=== Running file data/bipartite-g1.txt
      list ->  scaling fulkerson -> max flow: 150 runtime: 0.9059 ms
      list ->     ford fulkerson -> max flow: 150 runtime: 2.9903 ms
      list ->       preflow-push -> max flow: 150 runtime: 2.7808 ms
    matrix ->  scaling fulkerson -> max flow: 150 runtime: 1.0139 ms
    matrix ->     ford fulkerson -> max flow: 150 runtime: 4.0313 ms
    matrix ->       preflow-push -> max flow: 150 runtime: 2.1330 ms

=== Running file data/bipartite-g2.txt
      list ->  scaling fulkerson -> max flow: 898 runtime: 8.8305 ms
      list ->     ford fulkerson -> max flow: 898 runtime: 42.9594 ms
      list ->       preflow-push -> max flow: 898 runtime: 366.6257 ms
    matrix ->  scaling fulkerson -> max flow: 898 runtime: 8.3157 ms
    matrix ->     ford fulkerson -> max flow: 898 runtime: 39.9892 ms
    matrix ->       preflow-push -> max flow: 898 runtime: 196.6329 ms

=== Running file data/fixed-degree-100v-5out-25min-200max.txt
      list ->  scaling fulkerson -> max flow: 517 runtime: 5.9925 ms
      list ->     ford fulkerson -> max flow: 517 runtime: 89.7419 ms
      list ->       preflow-push -> max flow: 517 runtime: 959.4327 ms
    matrix ->  scaling fulkerson -> max flow: 517 runtime: 6.5834 ms
    matrix ->     ford fulkerson -> max flow: 517 runtime: 100.1376 ms
    matrix ->       preflow-push -> max flow: 517 runtime: 401.8254 ms

=== Running file data/fixed-degree-20v-3out-4min-355max.txt
      list ->  scaling fulkerson -> max flow: 368 runtime: 0.6255 ms
      list ->     ford fulkerson -> max flow: 368 runtime: 1.0047 ms
      list ->       preflow-push -> max flow: 368 runtime: 12.9956 ms
    matrix ->  scaling fulkerson -> max flow: 368 runtime: 0.5458 ms
    matrix ->     ford fulkerson -> max flow: 368 runtime: 0.5533 ms
    matrix ->       preflow-push -> max flow: 368 runtime: 9.0467 ms

=== Running file data/mesh-medium.txt
      list ->  scaling fulkerson -> max flow: 39 runtime: 6.9507 ms
      list ->     ford fulkerson -> max flow: 39 runtime: 12.0918 ms
      list ->       preflow-push -> max flow: 39 runtime: 1379.6974 ms
    matrix ->  scaling fulkerson -> max flow: 39 runtime: 7.7922 ms
    matrix ->     ford fulkerson -> max flow: 39 runtime: 12.4233 ms
    matrix ->       preflow-push -> max flow: 39 runtime: 354.3195 ms

=== Running file data/mesh-small.txt
      list ->  scaling fulkerson -> max flow: 6 runtime: 0.1404 ms
      list ->     ford fulkerson -> max flow: 6 runtime: 0.1285 ms
      list ->       preflow-push -> max flow: 6 runtime: 0.3872 ms
    matrix ->  scaling fulkerson -> max flow: 6 runtime: 0.1462 ms
    matrix ->     ford fulkerson -> max flow: 6 runtime: 0.1394 ms
    matrix ->       preflow-push -> max flow: 6 runtime: 0.2929 ms

=== Running file data/random-n10-m10-cmin5-cmax10-f30.txt
      list ->  scaling fulkerson -> max flow: 25 runtime: 0.2365 ms
      list ->     ford fulkerson -> max flow: 25 runtime: 0.3316 ms
      list ->       preflow-push -> max flow: 25 runtime: 0.6215 ms
    matrix ->  scaling fulkerson -> max flow: 25 runtime: 0.2557 ms
    matrix ->     ford fulkerson -> max flow: 25 runtime: 0.3688 ms
    matrix ->       preflow-push -> max flow: 25 runtime: 0.5352 ms

=== Running file data/random-n100-m100-cmin10-cmax20-f949.txt
      list ->  scaling fulkerson -> max flow: 949 runtime: 283.3276 ms
      list ->     ford fulkerson -> max flow: 949 runtime: 1270.5997 ms
      list ->       preflow-push -> max flow: 949 runtime: 3982.9697 ms
    matrix ->  scaling fulkerson -> max flow: 949 runtime: 231.2631 ms
    matrix ->     ford fulkerson -> max flow: 949 runtime: 1003.8288 ms
    matrix ->       preflow-push -> max flow: 949 runtime: 3191.6541 ms

=== Running file data/worst-case-short-paths-10.txt
      list ->  scaling fulkerson -> max flow: 65536 runtime: 0.1002 ms
      list ->     ford fulkerson -> max flow: 65536 runtime: 0.1161 ms
      list ->       preflow-push -> max flow: 65536 runtime: 0.2601 ms
    matrix ->  scaling fulkerson -> max flow: 65536 runtime: 0.1048 ms
    matrix ->     ford fulkerson -> max flow: 65536 runtime: 0.1258 ms
    matrix ->       preflow-push -> max flow: 65536 runtime: 0.1954 ms

=== Running file data/worst-case-short-paths-100.txt
      list ->  scaling fulkerson -> max flow: 65536 runtime: 0.4951 ms
      list ->     ford fulkerson -> max flow: 65536 runtime: 1.9518 ms
      list ->       preflow-push -> max flow: 65536 runtime: 7.5125 ms
    matrix ->  scaling fulkerson -> max flow: 65536 runtime: 0.7598 ms
    matrix ->     ford fulkerson -> max flow: 65536 runtime: 2.1738 ms
    matrix ->       preflow-push -> max flow: 65536 runtime: 2.5967 ms

=== Running file data/worst-case-short-paths-1000.txt
      list ->  scaling fulkerson -> max flow: 65536 runtime: 4.5268 ms
      list ->     ford fulkerson -> max flow: 65536 runtime: 30.2071 ms
      list ->       preflow-push -> max flow: 65536 runtime: 301.0891 ms
    matrix ->  scaling fulkerson -> max flow: 65536 runtime: 22.5860 ms
    matrix ->     ford fulkerson -> max flow: 65536 runtime: 48.2812 ms
    matrix ->       preflow-push -> max flow: 65536 runtime: 43.7524 ms

=== Running file data/worst-case-short-paths-250.txt
      list ->  scaling fulkerson -> max flow: 65536 runtime: 1.1319 ms
      list ->     ford fulkerson -> max flow: 65536 runtime: 7.6379 ms
      list ->       preflow-push -> max flow: 65536 runtime: 38.9473 ms
    matrix ->  scaling fulkerson -> max flow: 65536 runtime: 2.4712 ms
    matrix ->     ford fulkerson -> max flow: 65536 runtime: 8.9348 ms
    matrix ->       preflow-push -> max flow: 65536 runtime: 8.5107 ms

=== Running file data/worst-case-short-paths-3.txt
      list ->  scaling fulkerson -> max flow: 65536 runtime: 0.0638 ms
      list ->     ford fulkerson -> max flow: 65536 runtime: 0.0558 ms
      list ->       preflow-push -> max flow: 65536 runtime: 0.1181 ms
    matrix ->  scaling fulkerson -> max flow: 65536 runtime: 0.0775 ms
    matrix ->     ford fulkerson -> max flow: 65536 runtime: 0.0611 ms
    matrix ->       preflow-push -> max flow: 65536 runtime: 0.1035 ms

=== Running file data/worst-case-short-paths-50.txt
      list ->  scaling fulkerson -> max flow: 65536 runtime: 0.2635 ms
      list ->     ford fulkerson -> max flow: 65536 runtime: 0.5826 ms
      list ->       preflow-push -> max flow: 65536 runtime: 2.0054 ms
    matrix ->  scaling fulkerson -> max flow: 65536 runtime: 0.3507 ms
    matrix ->     ford fulkerson -> max flow: 65536 runtime: 0.6679 ms
    matrix ->       preflow-push -> max flow: 65536 runtime: 0.9108 ms

=== Running file data/worst-case-short-paths-500.txt
      list ->  scaling fulkerson -> max flow: 65536 runtime: 2.2026 ms
      list ->     ford fulkerson -> max flow: 65536 runtime: 28.8502 ms
      list ->       preflow-push -> max flow: 65536 runtime: 158.6574 ms
    matrix ->  scaling fulkerson -> max flow: 65536 runtime: 7.0266 ms
    matrix ->     ford fulkerson -> max flow: 65536 runtime: 14.0723 ms
    matrix ->       preflow-push -> max flow: 65536 runtime: 13.4915 ms
```
