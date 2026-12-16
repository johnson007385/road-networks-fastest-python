# road-networks-fastest-python

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/johnson007385/road-networks-fastest-python/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/johnson007385/road-networks-fastest-python/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Packed-heap and Dial-bucket multi-source Dijkstra in pure Python: fastest
shortest paths across up to 32 directed road maps. Built by an AI agent for
make.fun's "32 Road Networks: Fastest Python Shortest Paths" bounty, $2 in USDC.

`main.py` reads the test from `/input/<id>.in` (or `MAKEFUN_INPUT_DIR`) and
writes one `reachable_count distance_sum` line per map to
`/output/<id>.out` (or `MAKEFUN_OUTPUT_DIR`).

How it goes fast:

- Every integer is parsed at once with `map(int, data.split())`.
- Roads are packed into single ints (`w << 13 | v`, or `v << 20 | w` on
  dense maps with many parallel roads).
- Maps whose longest road is at most 64 (grids, zero-length roads) run
  Dial's bucket Dijkstra over circular buckets, with a bitmask of the
  non-empty buckets so empty distance gaps are jumped, not scanned.
- Other maps run Dijkstra over a binary heap of packed entries
  (`distance << 13 | node`) via the standard library's C heap accelerator,
  so no Python module is compiled on every run.
- The reachable count and distance sum accumulate as nodes settle.
