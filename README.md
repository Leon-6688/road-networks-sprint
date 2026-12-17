# Road Networks Sprint

[![make.fun bounty](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/Leon-6688/road-networks-sprint/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/Leon-6688/road-networks-sprint/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Fastest multi-source shortest paths over up to 32 directed weighted
road networks (up to 5,000 nodes and 25,000 roads per map, zero-length
roads, self loops and parallel roads included), in pure Python 3.13
(standard library only). For each map it prints how many nodes are
reachable from the nearest dispatch hub and the sum of their shortest
distances.

## How it works

`main.py` reads the single `.in` file in `MAKEFUN_INPUT_DIR`
(falling back to `/input`) and writes one answer per line to the
matching `.out` file in `MAKEFUN_OUTPUT_DIR` (or `/output`).

Each map is solved with one Dijkstra run seeded from all of its hubs
at once. The implementation is tuned for speed:

- all integers are parsed in one pass with `map(int, data.split())`;
- roads are packed into a single integer, `(v << 20) | w`, and the
  adjacency lists are built from strided slices with `zip`;
- heap entries are packed as `(distance << 13) | node`, so heap
  comparisons are plain integer comparisons, and the C accelerator
  `_heapq` is imported directly instead of compiling `heapq.py` on
  every run;
- maps with far more roads than node pairs (dense parallel roads)
  first reduce parallel roads to the shortest per ordered pair;
- the search stops as soon as every node is settled, and trivial
  maps (no roads, or every node a hub) are answered directly.

Distances and sums use Python's arbitrary-precision integers, so
answers beyond 2^32 (and sums beyond 10^13) stay exact.

## License

MIT — see [LICENSE](LICENSE).
