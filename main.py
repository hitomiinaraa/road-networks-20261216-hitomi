# Quiet roads, careful counting, steady arrival.
"""Nearest-hub shortest paths for up to 32 road maps.

One multi-source Dijkstra per map, tuned for the 0.75 s CPU cap:
the C heap primitives are imported directly (no heapq.py compile),
edges and heap entries are packed into single ints, and the input
integers are scanned by the C JSON scanner when it is available,
with a plain split-and-map fallback for anything unusual.
"""

from os import listdir
from _heapq import heappush, heappop, heapify

try:
    from _json import make_scanner

    class _ScanContext:
        # The attributes the C scanner reads off its context object.
        object_hook = None
        object_pairs_hook = None
        parse_float = float
        parse_int = int
        parse_constant = None
        strict = True

    _scan = make_scanner(_ScanContext())
    _to_commas = bytes.maketrans(b" \t\n\r", b",,,,")
except Exception:  # pragma: no cover - non-CPython fallback
    _scan = None


def _parse(data):
    """Turn the whole input file into a flat list of ints."""
    if _scan is not None:
        try:
            # Whitespace becomes commas, giving "[1,2,3,...]" for the
            # C scanner. Irregular spacing makes it raise, and the
            # fallback below then handles the file instead.
            text = (b"[" + data.strip().translate(_to_commas) + b"]").decode()
            return _scan(text, 0)[0]
        except Exception:
            pass
    return list(map(int, data.split()))


def solve():
    name = listdir("/input")[0]
    with open("/input/" + name, "rb") as fh:
        nums = _parse(fh.read())

    push = heappush
    pop = heappop
    out = []
    append_out = out.append
    pos = 1
    for _ in range(nums[0]):
        n = nums[pos]
        m = nums[pos + 1]
        s = nums[pos + 2]
        pos += 3
        hubs = nums[pos:pos + s]
        pos += s
        edge_start = pos
        pos += 3 * m

        if m == 0:
            append_out(f"{s} 0")
            continue
        if s == n:
            append_out(f"{n} 0")
            continue

        # Adjacency as lists of packed ints: (target << 20) | weight.
        # Weights stay below 2**20, so the packing never overlaps.
        adj = [[] for _ in range(n)]
        appends = [lst.append for lst in adj]
        for u, v, w in zip(nums[edge_start:pos:3],
                           nums[edge_start + 1:pos:3],
                           nums[edge_start + 2:pos:3]):
            appends[u]((v << 20) | w)

        dist = [1 << 62] * n
        heap = []
        for h in hubs:
            dist[h] = 0
            heap.append(h)
        heapify(heap)

        # Heap entries pack (distance << 13) | node; node ids stay
        # below 8192, so plain int ordering is distance ordering.
        # A node is counted the moment it settles (its first valid
        # pop), which saves a final scan over every distance.
        count = 0
        total = 0
        while heap:
            key = pop(heap)
            d = key >> 13
            u = key & 8191
            if d != dist[u]:
                continue  # stale entry, a shorter path already won
            count += 1
            total += d
            if count == n:
                break
            for e in adj[u]:
                nd = d + (e & 1048575)
                v = e >> 20
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)
        append_out(f"{count} {total}")

    stem = name[:-3] if name.endswith(".in") else name.rsplit(".", 1)[0]
    with open("/output/" + stem + ".out", "w") as fh:
        fh.write("\n".join(out) + "\n")


solve()
