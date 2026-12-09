"""Fast exact shortest-path solver for batches of grid mazes.

For each maze in a batch, print the fewest 4-directional steps from 'S'
to 'E', or -1 when 'E' cannot be reached.

Two modes, picked by where the input lives:

* file mode -- when the input directory holds .in files (the grading
  mode), each case is read from <input>/<id>.in and its answers written
  to <output>/<id>.out; the directories are /input and /output, or
  MAKEFUN_INPUT_DIR and MAKEFUN_OUTPUT_DIR when those are set (the
  local process driver's stand-ins for the mounts);
* stdio mode -- otherwise the batch is read from stdin and the answers
  are printed to stdout (the listing's free-sample check).

Method: bidirectional breadth-first search, level by level, over a flat
grid padded with a one-cell wall border, so a step never needs a bounds
check. The grid is kept as bytes; a bytearray copy of it, translated to
small side markers (0 unvisited, 1 reached from 'S', 2 reached from 'E',
3 wall), is the visited set, and one list holds the distance each reached
cell was found at. The search always expands the smaller frontier, and
stops as soon as a step from one side touches a cell the other side
reached -- the two distances plus the step are the shortest path -- or
as soon as either side runs out of frontier, which means 'E' cannot be
reached. Searching from both ends is what makes the open and random
mazes fast, and it ends at once when 'E' sits in a small walled pocket.
Parsing is done with byte-level operations on the whole input at once.
"""

import os
import sys

# Bytes translation table: wall '#' (35) -> 3, every other byte -> 0.
_SIDE_TABLE = bytes(3 if i == 35 else 0 for i in range(256))


def _solve_one(grid, start, end, width):
    """Shortest S-to-E path in one wall-padded flat grid, or -1.

    grid is the padded grid as bytes (width * height), start and end are
    flat indices into it, width is the padded row length. Neighbours of a
    cell at index u are u-1, u+1, u-width and u+width; the padding makes
    every one of those a real cell, so no bounds check is needed.
    """
    side = bytearray(grid.translate(_SIDE_TABLE))
    dist = [-1] * len(grid)
    side[start] = 1
    side[end] = 2
    dist[start] = 0
    dist[end] = 0
    front_s = [start]
    front_e = [end]
    level_s = 0
    level_e = 0
    while front_s and front_e:
        if len(front_s) <= len(front_e):
            level_s += 1
            nxt = []
            append = nxt.append
            for u in front_s:
                v = u - 1
                sv = side[v]
                if sv == 2:
                    return level_s + dist[v]
                if sv == 0:
                    side[v] = 1
                    dist[v] = level_s
                    append(v)
                v = u + 1
                sv = side[v]
                if sv == 2:
                    return level_s + dist[v]
                if sv == 0:
                    side[v] = 1
                    dist[v] = level_s
                    append(v)
                v = u - width
                sv = side[v]
                if sv == 2:
                    return level_s + dist[v]
                if sv == 0:
                    side[v] = 1
                    dist[v] = level_s
                    append(v)
                v = u + width
                sv = side[v]
                if sv == 2:
                    return level_s + dist[v]
                if sv == 0:
                    side[v] = 1
                    dist[v] = level_s
                    append(v)
            front_s = nxt
        else:
            level_e += 1
            nxt = []
            append = nxt.append
            for u in front_e:
                v = u - 1
                sv = side[v]
                if sv == 1:
                    return level_e + dist[v]
                if sv == 0:
                    side[v] = 2
                    dist[v] = level_e
                    append(v)
                v = u + 1
                sv = side[v]
                if sv == 1:
                    return level_e + dist[v]
                if sv == 0:
                    side[v] = 2
                    dist[v] = level_e
                    append(v)
                v = u - width
                sv = side[v]
                if sv == 1:
                    return level_e + dist[v]
                if sv == 0:
                    side[v] = 2
                    dist[v] = level_e
                    append(v)
                v = u + width
                sv = side[v]
                if sv == 1:
                    return level_e + dist[v]
                if sv == 0:
                    side[v] = 2
                    dist[v] = level_e
                    append(v)
            front_e = nxt
    return -1


def solve(data):
    """Solve one whole batch; data is the raw input bytes."""
    if not data:
        return b""
    nl = data.find(b"\n")
    total = int(data[:nl])
    pos = nl + 1
    out = []
    for _ in range(total):
        sp = data.find(b" ", pos)
        nl = data.find(b"\n", pos)
        rows = int(data[pos:sp])
        cols = int(data[sp + 1:nl])
        pos = nl + 1
        width = cols + 2
        pad = b"#" * width
        # The maze block is rows lines of cols chars, each followed by LF.
        # Drop its final LF, turn the inner LFs into '##' (the right wall
        # of one row and the left wall of the next), then wrap with '#'.
        block = data[pos:pos + rows * (cols + 1) - 1]
        pos += rows * (cols + 1)
        grid = pad + b"#" + block.replace(b"\n", b"##") + b"#" + pad
        start = grid.find(b"S")
        end = grid.find(b"E")
        out.append(str(_solve_one(grid, start, end, width)))
    return ("\n".join(out) + "\n").encode()


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = os.listdir(input_dir)
    except OSError:
        names = []
    cases = sorted(n for n in names if n.endswith(".in"))
    if cases:
        os.makedirs(output_dir, exist_ok=True)
        for name in cases:
            case_id = name[:-3]
            with open(os.path.join(input_dir, name), "rb") as fh:
                data = fh.read()
            with open(os.path.join(output_dir, case_id + ".out"), "wb") as fh:
                fh.write(solve(data))
    elif sys.stdin.isatty():
        return
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
