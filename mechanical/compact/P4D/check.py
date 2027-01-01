"""Check binary STL connectivity and edge winding after export."""

import struct
from collections import Counter, defaultdict
from pathlib import Path

for p in sorted(Path(__file__).with_name("print").glob("*.stl")):
    edges = Counter()
    adj = defaultdict(set)
    for t in struct.iter_unpack("<12fH", p.read_bytes()[84:]):
        a, b, c = t[3:6], t[6:9], t[9:12]
        for i, j in [(a, b), (b, c), (c, a)]:
            edges[i, j] += 1
            adj[i].add(j)
    bad = sum(n != 1 or i == j or edges[j, i] != 1 for (i, j), n in edges.items())
    q = [next(iter(adj))]
    seen = set()
    while q:
        v = q.pop()
        if v not in seen:
            seen.add(v)
            q.extend(adj[v] - seen)
    print(p.name, bad, len(adj) - len(seen))
    assert not bad and len(seen) == len(adj), p
