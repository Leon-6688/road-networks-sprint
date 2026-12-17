"""Multi-source Dijkstra over up to 32 directed weighted maps.

Reads the single .in file in MAKEFUN_INPUT_DIR (fallback /input) and
writes one "reachable_count distance_sum" line per map to the matching
.out file in MAKEFUN_OUTPUT_DIR (fallback /output).

Speed notes (measured against tuple-edge / flat-array / hand-rolled-heap
variants on synthetic shapes of 30k-80k roads):
- All integers are parsed at once with map(int, data.split()).
- Roads are packed into one int, (v << 20) | w, valid because
  v < 5000 and w <= 1,000,000 < 2**20; adjacency is built with strided
  slices and zip.
- Heap entries are packed as (distance << 13) | node, valid because
  node < 5000 < 8192, so heap comparisons are plain int comparisons.
- _heapq is the C accelerator behind heapq; importing it directly
  avoids compiling heapq.py on every run in a read-only sandbox.
- When a map has far more roads than node pairs (m > 16*n*n, dense
  parallel roads), parallel roads are first reduced to the shortest
  per ordered pair.
- The search stops as soon as every node is settled.
"""

import os

try:
    from _heapq import heappop, heappush
except ImportError:  # pragma: no cover - _heapq ships with CPython
    from heapq import heappop, heappush


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = [n for n in os.listdir(in_dir) if n.endswith(".in")][0]
    with open(os.path.join(in_dir, name), "rb") as f:
        nums = list(map(int, f.read().split()))

    pop = heappop
    push = heappush
    inf = 1 << 62
    pos = 1
    lines = []
    for _ in range(nums[0]):
        n, m, s = nums[pos], nums[pos + 1], nums[pos + 2]
        pos += 3
        hubs = nums[pos:pos + s]
        pos += s
        end = pos + 3 * m
        if m == 0:
            lines.append(f"{s} 0")
            continue
        if s == n:
            lines.append(f"{n} 0")
            pos = end
            continue
        adj = [[] for _ in range(n)]
        if m > 16 * n * n:
            best = {}
            get = best.get
            for u, v, w in zip(nums[pos:end:3], nums[pos + 1:end:3],
                               nums[pos + 2:end:3]):
                k = (u << 13) | v
                cur = get(k)
                if cur is None or w < cur:
                    best[k] = w
            for k, w in best.items():
                adj[k >> 13].append(((k & 8191) << 20) | w)
        else:
            for u, v, w in zip(nums[pos:end:3], nums[pos + 1:end:3],
                               nums[pos + 2:end:3]):
                adj[u].append((v << 20) | w)
        pos = end

        dist = [inf] * n
        for h in hubs:
            dist[h] = 0
        # All hub entries are (0 << 13) | hub == hub, so the sorted
        # hub list is already a valid heap.
        heap = sorted(hubs)
        count = 0
        total = 0
        while heap:
            e = pop(heap)
            d = e >> 13
            u = e & 8191
            if d != dist[u]:
                continue
            count += 1
            total += d
            if count == n:
                break
            for x in adj[u]:
                v = x >> 20
                nd = d + (x & 1048575)
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)
        lines.append(f"{count} {total}")

    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
