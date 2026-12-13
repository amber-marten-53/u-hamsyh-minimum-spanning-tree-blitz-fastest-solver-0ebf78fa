"""Independent correctness check for main.py's MST total.

Two references, neither sharing code with the solver:

*   ``brute`` -- for tiny graphs, tries every set of n - 1 edges and keeps the
    cheapest that joins all n vertices without a cycle.
*   ``prim``  -- Prim's algorithm on a heap, a different algorithm from the
    Kruskal the entry uses, agreeing on larger random graphs too.

Everything is standard library only, as the entry is.  Run it from the
repository root:

    python3.13 -P -s tests/fuzz.py

It takes a second and prints the number of graphs it checked.
"""

import heapq
import itertools
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from main import mst_total  # noqa: E402  (the entry's own solver)


def prim(n, edges):
    """MST total by Prim's algorithm, or -1 when the graph is disconnected."""
    adjacency = [[] for _ in range(n)]
    for u, v, w in edges:
        adjacency[u].append((w, v))
        adjacency[v].append((w, u))
    seen = [False] * n
    seen[0] = True
    heap = [(w, v) for w, v in adjacency[0]]
    heapq.heapify(heap)
    total = 0
    joined = 1
    while heap and joined < n:
        w, v = heapq.heappop(heap)
        if seen[v]:
            continue
        seen[v] = True
        joined += 1
        total += w
        for w2, x in adjacency[v]:
            if not seen[x]:
                heapq.heappush(heap, (w2, x))
    return total if joined == n else -1


def brute(n, edges):
    """MST total by trying every (n - 1)-edge subset: tiny graphs only."""
    best = None
    for comb in itertools.combinations(range(len(edges)), n - 1):
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                x = parent[x]
            return x

        total = 0
        for i in comb:
            u, v, w = edges[i]
            a, b = find(u), find(v)
            if a == b:
                break
            parent[a] = b
            total += w
        else:
            if best is None or total < best:
                best = total
    return -1 if best is None else best


def tokens(n, edges):
    """The entry's input as the case file's whitespace-separated fields."""
    fields = [b"%d" % n, b"%d" % len(edges)]
    for u, v, w in edges:
        fields.extend((b"%d" % u, b"%d" % v, b"%d" % w))
    return fields


def main():
    random.seed(7)
    weights = [0, 1, 2, 3, 5, (1 << 62) - 1, 1 << 61]   # includes 0 and the cap
    for _ in range(4000):
        n = random.randrange(1, 8)
        m = random.randrange(0, 12)
        edges = [(random.randrange(n), random.randrange(n), random.choice(weights))
                 for _ in range(m)]                      # loops and repeats too
        got = mst_total(tokens(n, edges))
        want = prim(n, edges)
        if n <= 5 and m <= 8:
            assert brute(n, edges) == want, (n, edges)
        assert got == want, (n, edges, got, want)
    print("fuzz ok: 4000 random graphs agree with Prim and brute force")


if __name__ == "__main__":
    main()
