# 64-Maze Blitz — Fastest Python Solver

[![64-Maze Blitz](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/shieui/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/shieui/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Entry for [64-Maze Blitz: Fastest Python Solver Wins](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142):
`main.py` reads a batch of grid mazes and writes the fewest 4-directional
steps from `S` to `E` for each, or `-1` when `E` cannot be reached.

## Approach

**Bidirectional breadth-first search, level by level**, over a flat grid
padded with a one-cell wall border, so a step never needs a bounds check.
The grid is kept as bytes; a bytearray copy of it, translated to small
side markers (0 unvisited, 1 reached from `S`, 2 reached from `E`,
3 wall), is the visited set, and one list holds the distance each reached
cell was found at. The search always expands the smaller frontier and
stops as soon as a step from one side touches a cell the other side
reached — the two distances plus the step are the shortest path — or as
soon as either side runs out of frontier, which means `E` is unreachable.
Searching from both ends is what makes the open and random mazes fast,
and it ends at once when `E` sits in a small walled pocket. Parsing is
done with byte-level operations on the whole input at once (the maze
block is turned into the padded grid with a single `replace`).

The program is deterministic, pure Python 3 standard library, no
network, no external binaries.

## Running it

Grading mode (files): when `/input` holds `.in` files, each case is read
from `/input/<id>.in` and its answers written to `/output/<id>.out`:

```sh
python3 main.py
```

Sample mode (stdio): otherwise the batch is read from stdin and the
answers printed to stdout, so the listing's free-sample check works:

```sh
python3 main.py < sample.txt | python3 check_sample.py
```

## Verification

All three public examples reproduce their reference outputs byte for
byte, including the 40-maze practice test (~212,000 cells), which runs in
about 50 ms wall time on this machine, interpreter start included —
well inside the 0.75 s per-case cap.
