# 32 Road Networks: Fastest Python Shortest Paths

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/hitomiinaraa/road-networks-20261216-hitomi/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/hitomiinaraa/road-networks-20261216-hitomi/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Each input file holds up to 32 directed road maps. Every map names a
handful of hub towns, and the answer for a map is two numbers: how
many towns can be reached from the nearest hub, and the sum of those
shortest distances. Zero-length roads, parallel roads, self-loops and
unreachable towns are all allowed, and the sums can grow past 2^32.

## How it works

`main.py` runs one multi-source Dijkstra per map, with all hubs seeded
at distance zero. Because the score is raw CPU time under a 0.75 second
cap, the implementation leans on a few CPython specifics:

- The C heap primitives (`_heapq`) are imported directly, so the
  `heapq.py` module never has to be compiled at startup.
- Roads are packed into single ints, `(target << 20) | weight`, and
  heap entries into `(distance << 13) | node`, so the hot loop avoids
  tuple creation and unpacking.
- Input integers are scanned with the C JSON scanner (`_json`) after
  turning whitespace into commas, with a plain `split` + `map(int, ...)`
  fallback if anything about the file looks unusual.
- A town is added to the count and the distance sum the moment it
  settles, and the search stops early once every town has settled,
  which skips both a final scan and any stale heap entries.

Trivial maps are answered directly: no roads means only the hubs are
reachable, and a map where every town is a hub sums to zero.

## Run it

Place one input file in `/input/<id>.in`, then run:

```sh
python3 -P -s main.py
```

The answers land in `/output/<id>.out`, one line per map, as
`<reachable_count> <distance_sum>`. Python 3.13 standard library only.

Bounty: https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5
