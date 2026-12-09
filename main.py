"""Fastest-path solver for the 64-Maze Blitz bounty.

Reads a batch of mazes from /input/<id>.in (file mode, the graded mode) or
from stdin when /input does not exist, and writes one shortest-path length
per maze (or -1) to /output/<id>.out (or stdout in stdin mode).

Speed design (pure Python 3.13 stdlib):
  * whole input read as bytes and split once;
  * each maze copied into a flat grid padded with '#' walls, so neighbours
    need no bounds checks;
  * a `seen` array built with one C-level bytes.translate pass that marks
    walls as already seen, so the BFS inner loop needs a single test per
    neighbour instead of a wall test plus a seen test;
  * level-by-level BFS over two plain lists (no deque, no (row, col)
    tuples, no dicts/sets), which also makes the distance the level
    number -- no separate distance array;
  * per maze, a hybrid search: open grids use a bidirectional BFS (two
    frontiers expanding from S and E, the smaller one first), which visits
    far fewer cells when the answer is short and stops almost at once when
    one end sits in a small walled pocket; winding one-cell corridors use
    a plain single-sided BFS, where two frontiers only add overhead. The
    choice is made from the wall density of the first few rows (a cheap
    C-level count), so it costs almost nothing.
"""

import os
import sys

# translate table: '#' (35) -> 1 (blocked / already seen), anything else -> 0
_WALL = bytes(1 if i == 35 else 0 for i in range(256))


def _bfs(grid, width, start, end):
    """Shortest 4-directional path length, -1 when unreachable.

    grid: bytearray, flat, padded with '#' on every side.
    width: padded row width. start/end: flat indices of S and E.
    """
    seen = grid.translate(_WALL)
    seen[start] = 1
    queue = [start]
    dist = 0
    while queue:
        dist += 1
        nxt = []
        append = nxt.append
        for cell in queue:
            n = cell - 1
            if not seen[n]:
                if n == end:
                    return dist
                seen[n] = 1
                append(n)
            n = cell + 1
            if not seen[n]:
                if n == end:
                    return dist
                seen[n] = 1
                append(n)
            n = cell - width
            if not seen[n]:
                if n == end:
                    return dist
                seen[n] = 1
                append(n)
            n = cell + width
            if not seen[n]:
                if n == end:
                    return dist
                seen[n] = 1
                append(n)
        queue = nxt
    return -1


def _bfs_bi(grid, width, start, end):
    """Bidirectional BFS; same contract as _bfs.

    Two seen arrays (walls marked in both, so a cross-check can only fire
    on an open cell the other side really visited). The smaller frontier
    expands first, so a side trapped in a small pocket finishes quickly
    and an unreachable maze is settled without searching the whole grid.
    """
    seen_a = grid.translate(_WALL)
    seen_b = seen_a.copy()
    seen_a[start] = 1
    seen_b[end] = 1
    qa = [start]
    qb = [end]
    da = 0
    db = 0
    while qa and qb:
        if len(qa) <= len(qb):
            da += 1
            nxt = []
            append = nxt.append
            for cell in qa:
                n = cell - 1
                if not seen_a[n]:
                    if seen_b[n]:
                        return da + db
                    seen_a[n] = 1
                    append(n)
                n = cell + 1
                if not seen_a[n]:
                    if seen_b[n]:
                        return da + db
                    seen_a[n] = 1
                    append(n)
                n = cell - width
                if not seen_a[n]:
                    if seen_b[n]:
                        return da + db
                    seen_a[n] = 1
                    append(n)
                n = cell + width
                if not seen_a[n]:
                    if seen_b[n]:
                        return da + db
                    seen_a[n] = 1
                    append(n)
            qa = nxt
        else:
            db += 1
            nxt = []
            append = nxt.append
            for cell in qb:
                n = cell - 1
                if not seen_b[n]:
                    if seen_a[n]:
                        return da + db
                    seen_b[n] = 1
                    append(n)
                n = cell + 1
                if not seen_b[n]:
                    if seen_a[n]:
                        return da + db
                    seen_b[n] = 1
                    append(n)
                n = cell - width
                if not seen_b[n]:
                    if seen_a[n]:
                        return da + db
                    seen_b[n] = 1
                    append(n)
                n = cell + width
                if not seen_b[n]:
                    if seen_a[n]:
                        return da + db
                    seen_b[n] = 1
                    append(n)
            qb = nxt
    return -1


def solve(data):
    """Solve every maze in `data` (bytes); return a list of answer ints."""
    lines = data.split(b"\n")
    total = int(lines[0])
    idx = 1
    out = []
    append = out.append
    for _ in range(total):
        parts = lines[idx].split()
        idx += 1
        rows = int(parts[0])
        cols = int(parts[1])
        width = cols + 2
        # Flat grid padded with '#' on all sides.
        grid = bytearray(b"#" * ((rows + 2) * width))
        start = -1
        end = -1
        base = width + 1
        # Wall density of the first few rows decides the search: open
        # grids go bidirectional, winding corridors go single-sided.
        sample_rows = 8 if rows > 8 else rows
        sample_cells = sample_rows * cols
        sample_walls = 0
        for r in range(rows):
            row = lines[idx]
            idx += 1
            off = base + r * width
            grid[off:off + cols] = row
            if r < sample_rows:
                sample_walls += row.count(b"#")
            j = row.find(b"S")
            if j >= 0:
                start = off + j
            j = row.find(b"E")
            if j >= 0:
                end = off + j
        if (sample_cells - sample_walls) * 5 >= sample_cells * 3:
            append(_bfs_bi(grid, width, start, end))
        else:
            append(_bfs(grid, width, start, end))
    return out


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        in_path = "/input/" + name
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        with open(in_path, "rb") as f:
            data = f.read()
        answers = solve(data)
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + out_name, "wb") as f:
            f.write("\n".join(map(str, answers)).encode())
            f.write(b"\n")
    else:
        data = sys.stdin.buffer.read()
        answers = solve(data)
        sys.stdout.write("\n".join(map(str, answers)) + "\n")


if __name__ == "__main__":
    main()
