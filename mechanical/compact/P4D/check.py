"""Check binary STL connectivity and edge winding after export."""

import struct
from collections import Counter, defaultdict
from pathlib import Path

EXPECTED = {
    "P4D battery bridge.stl",
    "P4D gauge dummy.stl",
    "P4D gauge key L.stl",
    "P4D gauge key R.stl",
    "P4D pack section.stl",
    "P4D tray.stl",
    "P4D trial gauge.stl",
    "P4D trial saddle.stl",
}


def check_mesh(p):
    data = p.read_bytes()
    if len(data) < 84:
        raise ValueError(f"{p}: truncated STL header")
    count = struct.unpack_from("<I", data, 80)[0]
    if not count or len(data) != 84 + count * 50:
        raise ValueError(f"{p}: invalid STL triangle count")
    edges = Counter()
    adj = defaultdict(set)
    for t in struct.iter_unpack("<12fH", data[84:]):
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
    if bad or len(seen) != len(adj):
        raise ValueError(f"{p}: invalid winding or disconnected mesh")


def check_exports(folder):
    files = {p.name: p for p in folder.glob("*.stl") if p.is_file()}
    missing = EXPECTED - files.keys()
    if missing:
        raise FileNotFoundError(f"Missing STL exports: {sorted(missing)}")
    for name in sorted(files):
        check_mesh(files[name])


if __name__ == "__main__":
    check_exports(Path(__file__).with_name("print"))
