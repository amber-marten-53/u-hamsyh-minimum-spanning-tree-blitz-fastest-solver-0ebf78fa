# Minimum Spanning Tree Blitz: exact MST total, as fast as Python allows

An entry for the make.fun **Minimum Spanning Tree Blitz** competition: read one
undirected weighted graph and write the exact total weight of its minimum
spanning tree, or `-1` when the graph is not connected. Every entry that passes
all hidden cases is timed, and the fastest exact solver takes the places.

[![competition](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/competitions/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/amber-marten-53/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/rank.svg)](https://make.fun/competitions/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/amber-marten-53/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/reward.svg)](https://make.fun/competitions/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

## What it does

`main.py` is Kruskal's algorithm on one packed integer per edge:

- **One int per edge.** The weight goes in the high bits and the two 0-based
  endpoints in 17 bits each below it (2^17 = 131,072 covers the 50,000-vertex
  cap), so `(w << 34) | (u << 17) | v` sorts by weight with a plain C-level
  `list.sort()` and needs no tuple to unpack in the walk. The fields cannot
  carry into each other: an endpoint below 2^17 and a weight below 2^62 each
  stay inside their bits, and Python's ints never overflow.
- **One array for the forest.** Union-find keeps each root's component size as
  a negated parent entry, so a non-negative cell is a parent index and a
  negative one is a root with its size. Finds halve the path they walk, unions
  hang the smaller tree on the larger, and the walk stops at `n - 1` accepted
  edges.
- **No floating point anywhere.** Weights reach 2^62 - 1 and the answer reaches
  9.1e22, past 2^63, so weights are compared and summed as Python ints; the
  answer is written in full.

Fast paths that stay exact: `n < 2` is `0` (one vertex is connected by rule),
`m < n - 1` is `-1` (too few edges to join n vertices), loops are rejected by
the cycle test like any other cycle, and a graph whose edges run out with
components left over prints `-1`.

## Correctness

- All seven public examples print the expected answer, including the one whose
  answer passes 2^63 and the practice test (17,600 vertices, 50,600 edges).
- `tests/fuzz.py` checks 4,000 random small graphs, with loops, repeated edges,
  weights 0 and 2^62 - 1, and disconnected shapes, against two references that
  share no code with the solver: the brute force over every `n - 1` edge subset
  (tiny graphs) and Prim's algorithm on a heap (all of them). All agree.

```
python3.13 -P -s tests/fuzz.py          # fuzz ok: 4000 random graphs agree
```

## Measured on one laptop (AMD EPYC, CPython 3.13.5)

Run exactly as the grader runs an entry, `python3.13 -P -s main.py`, with the
case file in `MAKEFUN_INPUT_DIR` and the answer in `MAKEFUN_OUTPUT_DIR`, CPU
time from `wait4`, minimum of five runs:

| case | size | CPU | wall |
| --- | --- | --- | --- |
| practice test (public) | 17,600 v, 50,600 e | 39 ms | 39 ms |
| worst case at the round's limits, connected | 50,000 v, 100,000 e, 19-digit weights | 74 ms | 74 ms |
| worst case at the round's limits, disconnected | 50,000 v, 100,000 e | 73 ms | 74 ms |

The hidden cases hold at most 100,000 edges and each allows 1.05 to 1.28 seconds
of wall time with the interpreter's start included, so every case finishes with
a wide margin even on a slower, containerised grader.

## Layout

```
main.py          the entry: reads <id>.in, writes <id>.out
tests/fuzz.py    independent brute-force and Prim checks of the same solver
LICENSE          MIT
```
