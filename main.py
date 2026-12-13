"""Exact minimum spanning tree total weight, or -1 when the graph is not connected.

The grader runs this once per case: it hands the case's graph as the only file
in the input directory, ``<id>.in``, and reads the answer back from
``<id>.out`` in the output directory.  A container mounts those at ``/input``
and ``/output``; the local ``--driver process`` instead names them in
``MAKEFUN_INPUT_DIR`` and ``MAKEFUN_OUTPUT_DIR``.  Standard input and output
are not used.

Input format, from the rules: the first line holds ``n m``, then exactly ``m``
lines ``u v w`` -- an undirected edge between 0-based vertices ``u`` and ``v``
of weight ``w``.  1 <= n <= 50,000, 0 <= m <= 100,000, 0 <= w < 2**62.  Loops
(u == v) and repeated edges occur.  The answer can pass 2**63, so the sum is
kept in Python's arbitrary-precision int.

Algorithm: Kruskal.  Two details make it cheap in Python.

*   Every edge is packed into a single int, weight in the high bits, endpoint
    ``u`` above endpoint ``v``, 17 bits each (2**17 > 50,000, so no endpoint
    overflows its field and none of these shifts carries into another field).
    Sorting one list of ints by weight is then a plain C-level list sort, and
    the walk below needs no per-edge tuple to unpack.
*   Union-find keeps each root's size as a negated value in the parent array, so
    one list holds the whole forest: a non-negative entry is a parent index, a
    negative one marks a root and holds its component's size.  Finds halve the
    paths they walk, unions always hang the smaller tree on the larger, and the
    walk stops as soon as n - 1 edges are accepted -- an MST of a connected
    graph on n vertices.
"""

import os

SHIFT = 17                       # bits per vertex field; 2**17 = 131,072 > 50,000
MASK = (1 << SHIFT) - 1          # keeps the low vertex field
WEIGHT_SHIFT = 2 * SHIFT         # the weight lives above both vertex fields


def mst_total(tokens):
    """Total weight of a minimum spanning tree of the graph ``tokens`` holds, or -1."""
    n = int(tokens[0])
    m = int(tokens[1])
    if n < 2:                    # one vertex, no edge needed: connected by rule
        return 0
    if m < n - 1:                # too few edges to join n vertices
        return -1

    # One int per edge: (weight << 34) | (u << 17) | v.  Sorting sorts by weight,
    # and the vertex fields only order edges that weigh exactly the same.
    keys = [(int(tokens[i + 2]) << WEIGHT_SHIFT)
            | (int(tokens[i]) << SHIFT)
            | int(tokens[i + 1])
            for i in range(2, 3 * m + 1, 3)]
    keys.sort()

    parent = [-1] * n            # negative: root, and the component's size
    total = 0
    missing = n - 1              # tree edges still to accept
    for key in keys:
        u = (key >> SHIFT) & MASK
        v = key & MASK

        pu = parent[u]
        while pu >= 0:           # find u's root, halving the path walked
            gu = parent[pu]
            if gu >= 0:
                parent[u] = gu
            u = pu
            pu = gu
        pv = parent[v]
        while pv >= 0:
            gv = parent[pv]
            if gv >= 0:
                parent[v] = gv
            v = pv
            pv = gv

        if u == v:               # this edge closes a cycle, so no tree uses it
            continue

        if parent[u] > parent[v]:    # sizes are negated: the larger is the less
            u, v = v, u              # negative, and the smaller subtree moves
        parent[u] += parent[v]
        parent[v] = u
        total += key >> WEIGHT_SHIFT
        missing -= 1
        if not missing:
            return total
    return -1                    # the edges run out with components left over


def main():
    src = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    dst = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(src)[0]    # the case's one input file, <id>.in
    out = (name[:-3] + ".out") if name.endswith(".in") else (name + ".out")
    with open(os.path.join(src, name), "rb") as handle:
        tokens = handle.read().split()   # ASCII: ints split on any whitespace
    with open(os.path.join(dst, out), "wb") as handle:
        handle.write(b"%d\n" % mst_total(tokens))


if __name__ == "__main__":
    main()
